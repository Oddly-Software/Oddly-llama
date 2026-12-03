#!/usr/bin/env python3
"""Pick the quick set's problems from a LiveCodeBench file with a fixed seed and print them as JSON.

The result is pasted into quickset.json once; rerunning with the same file and seed gives the same list.
"""
import argparse
import json
import random
from pathlib import Path

from lcb import load_rows

# (difficulty, platform, count): 4 easy, 4 medium, 3 hard, both sites in each step.
PLAN = [('easy', 'atcoder', 2), ('easy', 'leetcode', 2), ('medium', 'atcoder', 2), ('medium', 'leetcode', 2),
        ('hard', 'atcoder', 1), ('hard', 'leetcode', 2)]


def select(rows, seed):
    rng = random.Random(seed)
    picked = []
    for difficulty, platform, count in PLAN:
        pool = sorted(q for q, r in rows.items() if r['difficulty'] == difficulty and r['platform'] == platform)
        for q in rng.sample(pool, count):
            r = rows[q]
            picked.append({'id': q, 'difficulty': difficulty, 'platform': platform, 'title': r['question_title'],
                           'date': r['contest_date'][:10]})
    return picked


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dataset', type=Path)
    p.add_argument('--seed', type=int, default=20261204)
    a = p.parse_args()
    print(json.dumps(select(load_rows(a.dataset), a.seed), indent=2))


if __name__ == '__main__':
    main()
