#!/usr/bin/env python3
"""Compare two llama-eval-callback dumps (processor-only against the card) node by node (8 Dec 2026).

llama-eval-callback prints every graph node: a header line (name, type, op, shapes), the first and last
3 values along each dimension, and the sum. This reads both dumps, pairs nodes in graph order by name,
and reports each node's largest relative difference over the printed values plus the relative difference
of the sums. The first nodes above the threshold point at the operation where the card starts to differ.

Usage: tensor-compare.py cpu.log card.log [--threshold 0.02] [--show 40]
Note: with the callback active the scheduler hands over each node separately, so fused card paths may not
run; a dump that agrees everywhere means the difference is in a fused path (or depends on batch layout).
"""
import argparse
import re
import sys

HEAD = re.compile(r'common_debug_cb_eval:\s+(\S+) = \((\S+)\)\s+(\S+)\((.*)\) = \{(.*)\}')
NUM = re.compile(r'-?\d+\.\d+(?:e[-+]?\d+)?|-?nan|-?inf', re.I)


def parse(path):
    nodes, cur = [], None
    with open(path, errors='replace') as f:
        for line in f:
            m = HEAD.search(line)
            if m:
                cur = {'name': m.group(1), 'type': m.group(2), 'op': m.group(3), 'shape': m.group(5),
                       'vals': [], 'sum': None}
                nodes.append(cur)
                continue
            if cur is None:
                continue
            s = line.strip()
            if s.startswith('sum ='):
                cur['sum'] = float(s.split('=')[1])
            elif s.startswith('[') and s.endswith('],') and NUM.search(s):
                cur['vals'] += [float(x) for x in NUM.findall(s)]
    return nodes


def rel(a, b):
    d = abs(a - b)
    s = max(abs(a), abs(b), 1e-3)
    return d / s


def main():
    p = argparse.ArgumentParser()
    p.add_argument('cpu')
    p.add_argument('card')
    p.add_argument('--threshold', type=float, default=0.02)
    p.add_argument('--show', type=int, default=40)
    a = p.parse_args()
    cpu, card = parse(a.cpu), parse(a.card)
    by_name = {}
    for n in card:
        by_name.setdefault(n['name'], []).append(n)
    print(f'nodes: processor {len(cpu)}, card {len(card)}')
    seen, shown, missing = {}, 0, 0
    for n in cpu:
        k = seen.get(n['name'], 0)
        seen[n['name']] = k + 1
        lst = by_name.get(n['name'], [])
        if k >= len(lst):
            missing += 1
            continue
        c = lst[k]
        if len(n['vals']) != len(c['vals']) or not n['vals']:
            continue
        # scale-aware: compare each value against the largest printed magnitude of the node
        scale = max(max(abs(v) for v in n['vals']), 1e-3)
        vmax = max(abs(x - y) for x, y in zip(n['vals'], c['vals'])) / scale
        srel = rel(n['sum'], c['sum']) if n['sum'] is not None and c['sum'] is not None else 0.0
        if vmax > a.threshold and shown < a.show:
            print(f"{n['name']:28s} {n['op']:14s} {n['shape']:22s} values {vmax:8.4f}  sum {srel:8.4f}")
            shown += 1
    print(f'{shown} nodes above {a.threshold} shown; {missing} processor nodes had no card match')


if __name__ == '__main__':
    sys.exit(main())
