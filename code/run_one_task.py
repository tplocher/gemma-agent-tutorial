"""Run ONE competition task through the official harness (swegemma) the way the scorer does.

  reference  apply the task's known fix   -> must pass  (checks your test environment)
  baseline   apply no patch at all        -> must fail  (checks that the tests detect the bug)
  agent      run your package against the model server at http://127.0.0.1:8000/v1

Usage (inside the Python 3.13 harness environment):
  python run_one_task.py MODE TASK_ID --data harness/comp --package my_package --out results/
"""
import argparse
import asyncio
from pathlib import Path

import yaml
from adk_eval_core.tracing import SessionTrace
from adk_submission import ModelRegistry
from google.adk.agents.context_cache_config import ContextCacheConfig
from google.adk.apps._configs import EventsCompactionConfig
from swegemma.config import EvalConfig, build_submission_limits
from swegemma.evaluate import Evaluator
from swegemma.models import load_tasks

ALIAS = "gemma-4-31b-it-qat-w4a16-ct"
DEFAULT_BUDGETS = {"timeout_seconds": 300, "max_tool_calls": 100, "max_time_minutes": 60, "max_turns": 500}


def scorer_registry():
    """Model registry exactly as the scorer builds it (LiteLLM reasoning patch, no LiteLLM-level retries)."""
    from adk_submission.resolvers.generation import install_litellm_reasoning_patch
    from adk_submission.server import VllmConfig, VllmServer
    server = VllmServer(VllmConfig(model=ALIAS, host="127.0.0.1", port=8000))
    registry = server.create_model_registry(aliases={ALIAS: ALIAS}, model_prefix="openai/")
    install_litellm_reasoning_patch()
    return registry


def package_budgets(package):
    path = Path(package) / "eval_config.yaml"
    budgets = dict(DEFAULT_BUDGETS)
    if path.is_file():
        budgets.update((yaml.safe_load(path.read_text()) or {}).get("evaluation", {}))
    return budgets


class ReferenceEvaluator(Evaluator):
    """Skips the agent and 'submits' the task's known fix."""
    async def _run_agent_sandbox(self, task, snapshot_path, task_index, total_tasks, **kwargs):
        trace = SessionTrace()
        trace.start()
        return task.patch, None, trace


async def main(a):
    data = Path(a.data)
    task = next(t for t in load_tasks(data / "tasks.jsonl") if t.instance_id == a.task_id)
    limits, constraints = build_submission_limits()
    config = EvalConfig(
        tasks_path=data / "tasks.jsonl", snapshots_dir=data / "snapshots", wheels_dir=data / "wheels",
        graph_dir=str(data / "graphs"), embeddings_dir=str(data / "embeddings"),
        results_dir=Path(a.out), submission_dir=Path(a.package),
        models=scorer_registry() if a.mode == "agent" else ModelRegistry(),
        sandbox="subprocess", task_ids=[task.instance_id], concurrency=1, display_mode="quiet",
        skip_agent_patch=a.mode == "baseline", limits=limits, generation_constraints=constraints,
        # The scorer's context management (HARNESS_README 7.2); EvalConfig leaves both off by default.
        events_compaction_config=EventsCompactionConfig(compaction_interval=15, overlap_size=2,
                                                        token_threshold=14336, event_retention_size=5),
        context_cache_config=ContextCacheConfig(min_tokens=2048, ttl_seconds=1800, cache_intervals=10),
        **package_budgets(a.package))
    evaluator = (ReferenceEvaluator if a.mode == "reference" else Evaluator)(config)
    try:
        result = await evaluator.evaluate_task(task)
    finally:
        for sandbox_id in list(getattr(evaluator.sandbox, "sandboxes", {})):
            evaluator.sandbox.stop(sandbox_id)
    print(f"{task.instance_id} {a.mode}: resolved={result.resolved} exit={result.test_exit_code} "
          f"tool_calls={getattr(result, 'tool_calls', 0)} seconds={result.duration_seconds:.0f}")
    (Path(a.out) / f"{task.instance_id}.{a.mode}.patch").write_text(result.agent_patch or "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["reference", "baseline", "agent"])
    parser.add_argument("task_id")
    parser.add_argument("--data", default="harness/comp")
    parser.add_argument("--package", default="harness/comp/sample_submission")
    parser.add_argument("--out", default="results")
    asyncio.run(main(parser.parse_args()))
