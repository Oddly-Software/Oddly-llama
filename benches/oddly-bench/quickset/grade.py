"""Marks a model's program against a LiveCodeBench problem's tests.

Same rules as LiveCodeBench: 6 s per test, LiveCodeBench's imports in front of the program, output compared line by line with numbers compared exactly as decimals, and the first failure ends the problem.
Model-written code runs in a separate Python process with no network (unshare -rn), a 4 GB memory cap and a throwaway folder. This is a safety margin, not a full sandbox.
"""
import json
import resource
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal, InvalidOperation
from pathlib import Path

from prelude import PRELUDE

HERE = Path(__file__).resolve().parent
MEMORY = 4 << 30
SANDBOX = ['unshare', '-rn'] if shutil.which('unshare') else []


def _limits():
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY, MEMORY))


def _lines(text):
    return [line.strip() for line in text.strip().split('\n')]


def same_output(got, want):
    """LiveCodeBench's stdin/stdout comparison."""
    got, want = _lines(got), _lines(want)
    if len(got) != len(want):
        return False
    for g, w in zip(got, want):
        if g == w:
            continue
        try:
            if [Decimal(x) for x in g.split()] != [Decimal(x) for x in w.split()]:
                return False
        except InvalidOperation:
            return False
    return True


def _run(cmd, cwd, stdin, timeout):
    return subprocess.run(SANDBOX + cmd, cwd=cwd, input=stdin, capture_output=True, text=True,
                          timeout=timeout, preexec_fn=_limits)


def _grade_stdin(sol, tmp, cases, timeout):
    out = {'passed': 0, 'total': len(cases)}
    for i, (inp, want) in enumerate(cases):
        try:
            # 1 s extra for starting Python and LiveCodeBench's imports, which their in-process runner does not pay per test.
            r = _run([sys.executable, '-I', str(sol)], tmp, inp, timeout + 1)
        except subprocess.TimeoutExpired:
            out.update(verdict='time limit', failed_case=i)
            return out
        if r.returncode != 0:
            out.update(verdict='runtime error', failed_case=i, detail=r.stderr.strip()[-300:])
            return out
        if not same_output(r.stdout, want):
            out.update(verdict='wrong answer', failed_case=i,
                       detail=f'got {r.stdout.strip()[:150]!r} want {want.strip()[:150]!r}')
            return out
        out['passed'] += 1
    out['verdict'] = 'pass'
    return out


def _grade_call(sol, tmp, fn_name, cases, timeout):
    job = json.dumps({'fn_name': fn_name, 'cases': cases, 'timeout': timeout, 'prelude': PRELUDE})
    shutil.copy(HERE / 'grade_child.py', tmp / 'grade_child.py')
    try:
        r = _run([sys.executable, '-I', 'grade_child.py', str(sol)], tmp, job, (timeout + 1) * len(cases) + 5)
    except subprocess.TimeoutExpired:
        return {'passed': 0, 'total': len(cases), 'verdict': 'time limit', 'detail': 'whole run'}
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {'passed': 0, 'total': len(cases), 'verdict': 'runtime error', 'detail': r.stderr.strip()[-300:]}


def grade(code, fn_name, cases, timeout=6):
    """Return {'verdict', 'passed', 'total', ...}; verdict is 'pass' only when every test passes."""
    if not code.strip():
        return {'verdict': 'no code', 'passed': 0, 'total': len(cases)}
    with tempfile.TemporaryDirectory(prefix='oddly-quickset-') as d:
        tmp = Path(d)
        sol = tmp / 'solution.py'
        if fn_name:
            sol.write_text(code, encoding='utf-8')
            return _grade_call(sol, tmp, fn_name, cases, timeout)
        sol.write_text(PRELUDE + '\n' + code, encoding='utf-8')
        return _grade_stdin(sol, tmp, cases, timeout)
