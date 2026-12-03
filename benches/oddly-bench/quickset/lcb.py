"""Reading LiveCodeBench code_generation_lite rows and turning them into prompts.

The prompt wording is LiveCodeBench's generic template (lcb_runner/prompts/code_generation.py, MIT licence) so scores stay comparable with theirs.
"""
import base64
import io
import json
import pickle
import zlib

SYSTEM = ('You are an expert Python programmer. You will be given a question (problem specification) and will '
          'generate a correct Python program that matches the specification and passes all tests.')
WITH_STARTER = ('You will use the following starter code to write the solution to the problem and enclose your code '
                'within delimiters.')
WITHOUT_STARTER = ('Read the inputs from stdin solve the problem and write the answer to stdout (do not directly test '
                   'on the sample inputs). Enclose your code within delimiters as follows. Ensure that when the python '
                   'program runs, it reads the inputs, runs the algorithm and writes output to STDOUT.')


class _StringsOnly(pickle.Unpickler):
    # The hidden tests are a pickled string; refuse anything that could load code.
    def find_class(self, module, name):
        raise pickle.UnpicklingError(f'refused {module}.{name}')


def hidden_tests(row):
    s = row['private_test_cases']
    try:
        return json.loads(s)
    except ValueError:
        pass
    data = _StringsOnly(io.BytesIO(zlib.decompress(base64.b64decode(s)))).load()
    return json.loads(data)


def load_rows(path, ids=None):
    rows = {}
    with open(path, encoding='utf-8') as f:
        for line in f:
            row = json.loads(line)
            if ids is None or row['question_id'] in ids:
                rows[row['question_id']] = row
    return rows


def prompt(row):
    text = f"### Question:\n{row['question_content']}\n\n"
    if row['starter_code']:
        text += f"### Format: {WITH_STARTER}\n```python\n{row['starter_code']}\n```\n\n"
    else:
        text += f"### Format: {WITHOUT_STARTER}\n```python\n# YOUR CODE HERE\n```\n\n"
    return text + '### Answer: (use the provided format with backticks)\n\n'


def extract_code(answer):
    # LiveCodeBench takes the last fenced block of the answer.
    lines = answer.split('\n')
    fences = [i for i, line in enumerate(lines) if '```' in line]
    if len(fences) < 2:
        return ''
    return '\n'.join(lines[fences[-2] + 1:fences[-1]])


def tests(row):
    """Return (fn_name or None, [(input, output), ...]) with public tests first."""
    meta = json.loads(row['metadata'] or '{}')
    cases = json.loads(row['public_test_cases']) + hidden_tests(row)
    return meta.get('func_name'), [(c['input'], c['output']) for c in cases]
