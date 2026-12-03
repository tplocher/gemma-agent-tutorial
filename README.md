# Building a Coding Agent with Gemma 4

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24775040.svg)](https://doi.org/10.5281/zenodo.24775040)

**An introduction to agent frameworks, worked through the Kaggle Gemma 4 Developer Agent competition**

Thomas Plocher, assisted by Claude (Anthropic)

📄 **[Read the tutorial (PDF)](gemma-agent-tutorial.pdf)**

## What this is

A hands-on tutorial for readers who know Python, git and the basics of large language models, but are new to
agentic systems. It starts with a complete 75-line coding agent, explains the components every agent framework is
built from, and works through a real evaluation harness: the
[Google – The Gemma 4 Developer Agent](https://www.kaggle.com/competitions/gemma-4-developer-agent) competition on
Kaggle (2026), in which a declarative agent package drives Gemma 4 31B to fix issues in Python repositories.

You will learn:

- how coding agents and agent frameworks work (model serving, prompt assembly, tools, control loop, context
  management, budgets, sandboxing, verification, tracing, orchestration), with Google's Agent Development Kit as
  the example;
- how a SWE-bench-style harness runs and grades an agent;
- how to set up a local project that reproduces the harness, build practice tasks from merged pull requests, and
  compare agent versions with paired statistics;
- which parameters can be tuned and what changing them did in a real case study;
- how evaluations can be gamed (reward hacking) and how to design verifiers that resist it;
- what to reuse for your own agents and which areas of agent development to study next (49 references).

## Contents

| Path | Contents |
| --- | --- |
| `gemma-agent-tutorial.pdf` | The tutorial |
| `tex/` | LaTeX source of the tutorial |
| `code/mini_agent.py` | A complete agent loop in 75 lines, for any OpenAI-compatible server with tool calling |
| `code/run_one_task.py` | Run one competition task through the official harness, scorer-faithful (known fix, no fix, or your agent) |
| `code/compare_arms.py` | Paired comparison of two agent configurations with an exact sign test |
| `code/make_submission.py` | Pack and check an agent package as `submission.zip` |
| `package/` | The example agent package (our best configuration: public score 0.18) |

`mini_agent.py`, `compare_arms.py` and `make_submission.py` need only the Python standard library.
`run_one_task.py` needs the competition's harness (`swegemma` 0.2.11 and its libraries) on Python 3.13; the
tutorial (Section 7) explains the setup.

## Building the PDF

```bash
cd tex
xelatex gemma-agent-tutorial.tex   # run three times for references and table of contents
```

Requires a TeX distribution with XeLaTeX, Latin Modern fonts, TikZ/pgfplots and listings.

## Not included

The competition data (tasks, repository snapshots, code graphs, the harness and its documentation) belong to the
competition and are not part of this repository. Download them from the competition page after accepting its rules.

## Acknowledgements

The example package uses the generation and budget settings of the public Kaggle notebook
*Gemma 4 | Budget-Aware Coding Agent v2* by flexonafft (adapted from matterhorn3838's *Gemma 4 SuperAgent*).
The tutorial draws on the competition's research-track writeups and the 1st-place writeup; all are cited in the text.
This project is not affiliated with Google or Kaggle.

## License

- Tutorial text and figures: [CC BY 4.0](LICENSE-TEXT.md)
- Code and example package: [MIT](LICENSE)

## Citation

See [`CITATION.cff`](CITATION.cff), or use GitHub's "Cite this repository" button.
