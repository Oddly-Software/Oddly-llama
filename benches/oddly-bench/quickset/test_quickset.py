#!/usr/bin/env python3
"""Checks for the quick set's prompt, code extraction, marking and comparison. Run: python3 -m unittest test_quickset

The marking checks against real problems need the LiveCodeBench file in Testing/ and are skipped without it.
"""
import base64
import json
import pickle
import unittest
import zlib
from pathlib import Path

import lcb
from compare_quickset import compare
from grade import grade, same_output

HERE = Path(__file__).resolve().parent
MANIFEST = json.loads((HERE / 'quickset.json').read_text())
DATASET = HERE.parents[2] / MANIFEST['dataset']['local_path']

# Correct answers written by hand for the four easy problems, to prove the marker passes good code.
REFERENCE = {
    'abc394_b': 'n = int(input())\ns = [input() for _ in range(n)]\nprint("".join(sorted(s, key=len)))\n',
    'abc399_b': ('n = int(input())\np = list(map(int, input().split()))\n'
                 'for x in p:\n    print(1 + sum(1 for y in p if y > x))\n'),
    '3704': ('class Solution:\n    def countPartitions(self, nums: List[int]) -> int:\n'
             '        return len(nums) - 1 if sum(nums) % 2 == 0 else 0\n'),
    '3778': ('class Solution:\n    def transformArray(self, nums: List[int]) -> List[int]:\n'
             '        return sorted(x % 2 for x in nums)\n'),
    # A medium problem with the biggest test data of the set (N up to 500,000): a fast correct answer must not time out.
    'abc388_d': ('import sys\nd = sys.stdin.buffer.read().split()\nn = int(d[0])\na = list(map(int, d[1:1 + n]))\n'
                 'diff = [0] * (n + 2)\ncur = 0\nout = [0] * n\nfor i in range(n):\n    cur += diff[i]\n'
                 '    b = a[i] + cur\n    k = min(b, n - 1 - i)\n    diff[i + 1] += 1\n    diff[i + 1 + k] -= 1\n'
                 '    out[i] = b - k\nprint(" ".join(map(str, out)))\n'),
}


class Prompt(unittest.TestCase):
    def test_stdin_and_starter_formats(self):
        row = {'question_content': 'Q', 'starter_code': ''}
        self.assertIn('Read the inputs from stdin', lcb.prompt(row))
        self.assertIn('# YOUR CODE HERE', lcb.prompt(row))
        row['starter_code'] = 'class Solution:\n    def f(self): '
        self.assertIn('starter code', lcb.prompt(row))
        self.assertTrue(lcb.prompt(row).endswith('### Answer: (use the provided format with backticks)\n\n'))

    def test_last_fenced_block_is_taken(self):
        answer = 'Try:\n```python\nprint(1)\n```\nFinal:\n```python\nprint(2)\n```\n'
        self.assertEqual(lcb.extract_code(answer), 'print(2)')
        self.assertEqual(lcb.extract_code('no code here'), '')

    def test_hidden_tests_refuse_anything_but_text(self):
        good = base64.b64encode(zlib.compress(pickle.dumps('[{"input": "1", "output": "2"}]')))
        self.assertEqual(lcb.hidden_tests({'private_test_cases': good.decode()})[0]['output'], '2')
        bad = base64.b64encode(zlib.compress(pickle.dumps(Path('x'))))
        with self.assertRaises(pickle.UnpicklingError):
            lcb.hidden_tests({'private_test_cases': bad.decode()})


class Marking(unittest.TestCase):
    def test_output_comparison(self):
        self.assertTrue(same_output('1 2\n3\n', '1 2\n3'))
        self.assertTrue(same_output('0.50', '0.5'))
        self.assertFalse(same_output('1\n2', '1'))
        self.assertFalse(same_output('abc', 'abd'))

    def test_stdin_verdicts(self):
        cases = [('2 3', '5'), ('10 5', '15')]
        self.assertEqual(grade('a, b = map(int, input().split())\nprint(a + b)', None, cases)['verdict'], 'pass')
        wrong = grade('a, b = map(int, input().split())\nprint(a * b)', None, cases)
        self.assertEqual((wrong['verdict'], wrong['passed']), ('wrong answer', 0))
        self.assertEqual(grade('raise ValueError', None, cases)['verdict'], 'runtime error')
        self.assertEqual(grade('while True: pass', None, cases, timeout=1)['verdict'], 'time limit')
        self.assertEqual(grade('', None, cases)['verdict'], 'no code')

    def test_livecodebench_imports_are_available(self):
        self.assertEqual(grade('print(gcd(12, 18))', None, [('', '6')])['verdict'], 'pass')

    def test_no_network(self):
        code = 'import socket\nsocket.create_connection(("1.1.1.1", 80), timeout=2)\nprint(1)'
        self.assertEqual(grade(code, None, [('', '1')])['verdict'], 'runtime error')

    def test_function_verdicts(self):
        cases = [('[1, 2]\n3', '[1, 2, 3]'), ('[]\n1', '[1]')]
        ok = 'class Solution:\n    def add(self, a, x):\n        return tuple(a + [x])\n'
        self.assertEqual(grade(ok, 'add', cases)['verdict'], 'pass')
        wrong = grade(ok.replace('a + [x]', '[x] + a'), 'add', cases)
        self.assertEqual((wrong['verdict'], wrong['passed']), ('wrong answer', 0))
        slow = 'class Solution:\n    def add(self, a, x):\n        while True: pass\n'
        self.assertEqual(grade(slow, 'add', cases, timeout=1)['verdict'], 'time limit')
        self.assertEqual(grade('class Solution: pass', 'add', cases)['verdict'], 'compile error')
        noisy = 'class Solution:\n    def add(self, a, x):\n        print("debug")\n        return a + [x]\n'
        self.assertEqual(grade(noisy, 'add', cases)['verdict'], 'pass')


@unittest.skipUnless(DATASET.is_file(), 'LiveCodeBench file not downloaded')
class RealProblems(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = lcb.load_rows(DATASET, {p['id'] for p in MANIFEST['problems']})

    def test_manifest_problems_exist(self):
        self.assertEqual(len(self.rows), len(MANIFEST['problems']))
        for p in MANIFEST['problems']:
            self.assertEqual(self.rows[p['id']]['difficulty'], p['difficulty'])

    def test_reference_answers_pass_every_test(self):
        for q, code in REFERENCE.items():
            fn, cases = lcb.tests(self.rows[q])
            r = grade(code, fn, cases)
            self.assertEqual(r['verdict'], 'pass', (q, r))
            self.assertEqual(r['passed'], len(cases))

    def test_selection_is_repeatable(self):
        from select_quickset import select
        rows = lcb.load_rows(DATASET)
        picked = select(rows, MANIFEST['dataset']['seed'])
        self.assertEqual([p['id'] for p in picked], [p['id'] for p in MANIFEST['problems']])


class Compare(unittest.TestCase):
    def summary(self, verdicts, gen_tps):
        return {'model': 'm', 'problems': [{'id': k, 'difficulty': 'easy', 'verdict': v} for k, v in verdicts.items()],
                'speed': {'gen_tps': gen_tps, 'prompt_tps': 100.0}, 'passed': sum(v == 'pass' for v in verdicts.values())}

    def test_flags_new_failure_and_slowdown(self):
        base = self.summary({'a': 'pass', 'b': 'wrong answer'}, 16.0)
        run = self.summary({'a': 'wrong answer', 'b': 'pass'}, 15.0)
        flags = compare(run, base)['flags']
        self.assertTrue(any('a' in f and 'now fails' in f for f in flags))
        self.assertTrue(any('slower' in f for f in flags))

    def test_quiet_when_nothing_worse(self):
        base = self.summary({'a': 'pass'}, 16.0)
        self.assertEqual(compare(self.summary({'a': 'pass'}, 15.8), base)['flags'], [])


if __name__ == '__main__':
    unittest.main()
