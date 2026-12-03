"""Runs one LeetCode-style solution against its tests inside the sandboxed child process.

Reads {"fn_name", "cases": [[input, output], ...], "timeout", "prelude"} on stdin and the solution path as argv[1]; prints one JSON result.
Follows LiveCodeBench's grade_call_based: one JSON value per input line, tuples count as lists, stop at the first failure.
"""
import json
import signal
import sys


class Timeout(Exception):
    pass


def alarm(signum, frame):
    raise Timeout


def main():
    job = json.loads(sys.stdin.read())
    code = job['prelude'] + '\n\n' + open(sys.argv[1], encoding='utf-8').read()
    signal.signal(signal.SIGALRM, alarm)
    out = {'passed': 0, 'total': len(job['cases'])}
    try:
        signal.alarm(job['timeout'])
        env = {'__name__': 'solution'}
        exec(compile(code, 'solution.py', 'exec'), env)
        method = getattr(env['Solution'](), job['fn_name'])
        signal.alarm(0)
    except BaseException as e:
        signal.alarm(0)
        out.update(verdict='compile error', detail=repr(e)[:300])
        print(json.dumps(out))
        return
    for i, (inp, expected) in enumerate(job['cases']):
        args = [json.loads(line) for line in inp.split('\n')]
        want = json.loads(expected)
        try:
            signal.alarm(job['timeout'])
            got = method(*args)
            signal.alarm(0)
        except Timeout:
            out.update(verdict='time limit', failed_case=i)
            break
        except BaseException as e:
            signal.alarm(0)
            out.update(verdict='runtime error', failed_case=i, detail=repr(e)[:300])
            break
        if isinstance(got, tuple):
            got = list(got)
        if got != want:
            out.update(verdict='wrong answer', failed_case=i, detail=f'got {str(got)[:150]} want {str(want)[:150]}')
            break
        out['passed'] += 1
    else:
        out['verdict'] = 'pass'
    print(json.dumps(out))


if __name__ == '__main__':
    main()
