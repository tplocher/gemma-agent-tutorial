"""Paired comparison of two agent configurations ("arms") run on the same tasks.

Input: a JSON list of runs, each {"task_id": ..., "arm": ..., "resolved": true/false}.
Usage:  python compare_arms.py runs.json BASE VARIANT
"""
import json
import math
import sys
from collections import defaultdict


def sign_test(better, worse):
    """Two-sided exact sign test on the tasks where the arms differ (ties ignored)."""
    n, k = better + worse, min(better, worse)
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def compare(runs, base, variant):
    rate = defaultdict(lambda: defaultdict(list))
    for run in runs:
        rate[run["arm"]][run["task_id"]].append(bool(run["resolved"]))
    tasks = sorted(set(rate[base]) & set(rate[variant]))
    mean = lambda v: sum(v) / len(v)
    better = sum(mean(rate[variant][t]) > mean(rate[base][t]) for t in tasks)
    worse = sum(mean(rate[variant][t]) < mean(rate[base][t]) for t in tasks)
    for arm in (base, variant):
        passed = sum(sum(rate[arm][t]) for t in tasks)
        total = sum(len(rate[arm][t]) for t in tasks)
        print(f"{arm:>12}: {passed}/{total} runs passed ({100 * passed / total:.1f} %)")
    print(f"{len(tasks)} common tasks: variant better on {better}, worse on {worse}, "
          f"sign test p = {sign_test(better, worse):.3f}")


if __name__ == "__main__":
    compare(json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3])
