"""A minimal coding agent: the loop every agent framework implements.

Talks to any OpenAI-compatible server (vLLM, mlx_lm.server, ...) that supports tool calling.
Usage:  python mini_agent.py --repo /path/to/checkout --issue issue.md [--model NAME] [--base-url URL]
"""
import argparse
import json
import subprocess
import urllib.request

TOOLS = [
    {"type": "function", "function": {
        "name": "run_command",
        "description": "Run a bash command in the repository root and return its output.",
        "parameters": {"type": "object", "properties": {"command": {"type": "string"}},
                       "required": ["command"]}}},
    {"type": "function", "function": {
        "name": "submit_patch",
        "description": "Finish: return the current git diff as the solution.",
        "parameters": {"type": "object", "properties": {}}}},
]
SYSTEM = ("You are a software engineer. Fix the issue in the repository with the smallest correct change. "
          "Explore with grep and sed -n, edit with python or sed, verify with a targeted test, "
          "then call submit_patch.")


def chat(base_url, model, messages, temperature=1.0):
    body = json.dumps({"model": model, "messages": messages, "tools": TOOLS,
                       "temperature": temperature, "max_tokens": 2048}).encode()
    request = urllib.request.Request(base_url + "/chat/completions", body,
                                     {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        return json.load(response)["choices"][0]["message"]


def run_command(repo, command, timeout=60, limit=5000):
    try:
        done = subprocess.run(command, shell=True, cwd=repo, capture_output=True, text=True, timeout=timeout)
        output = f"exit_code={done.returncode}\n{done.stdout}{done.stderr}"
    except subprocess.TimeoutExpired:
        output = f"command timed out after {timeout} s"
    return output[:limit]                                   # tool output is truncated, as in the scorer


def solve(repo, issue, base_url, model, max_calls=24, max_turns=40):
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"Problem statement:\n{issue}"}]
    calls = 0
    for _ in range(max_turns):                              # 1. ask the model for the next step
        reply = chat(base_url, model, messages)
        messages.append({k: v for k, v in reply.items() if k in ("role", "content", "tool_calls")})
        tool_calls = reply.get("tool_calls") or []
        if not tool_calls:                                  # text only: nudge it back to work
            messages.append({"role": "user", "content": "Continue with a tool call, or call submit_patch."})
            continue
        for call in tool_calls:                             # 2. execute each requested tool
            name = call["function"]["name"]
            args = json.loads(call["function"].get("arguments") or "{}")
            if name == "submit_patch":
                return subprocess.run(["git", "diff"], cwd=repo, capture_output=True, text=True).stdout
            calls += 1
            result = run_command(repo, args.get("command", "")) if calls <= max_calls else "budget exhausted"
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})  # 3. observe
    return subprocess.run(["git", "diff"], cwd=repo, capture_output=True, text=True).stdout


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--issue", required=True)
    parser.add_argument("--model", default="gemma-4-31b-it-qat-w4a16-ct")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000/v1")
    arguments = parser.parse_args()
    patch = solve(arguments.repo, open(arguments.issue).read(), arguments.base_url, arguments.model)
    print(patch or "(no patch)")
