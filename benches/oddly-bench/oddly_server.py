"""Starting and stopping llama-server for Oddly bench runs, under the kernel monitor wrapper."""
import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WRAPPER = ROOT / 'research-handover' / 'scripts' / 'v04-monitored-run.py'


def load_model(key):
    return json.loads((Path(__file__).resolve().parent / 'models.json').read_text())[key]


def request(port, path, body=None, timeout=30):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f'http://127.0.0.1:{port}{path}', data=data,
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def children(pid):
    found = []
    for stat in Path('/proc').glob('[0-9]*/stat'):
        try:
            fields = stat.read_text().rsplit(')', 1)[1].split()
        except OSError:
            continue
        if int(fields[1]) == pid:
            found.append(int(stat.parent.name))
    return found


def wait_ready(port, proc, timeout):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if proc.poll() is not None:
            return False
        try:
            if request(port, '/health', timeout=5).get('status') == 'ok':
                return True
        except Exception:
            pass
        time.sleep(2)
    return False


def server_cmd(model, port, seed, ctx=None):
    if not os.environ.get('BIN'):
        sys.exit('BIN is not set: source research-handover/runtime-env.sh first')
    args = list(model['server_args'])
    if ctx:
        args[args.index('-c') + 1] = str(ctx)
    return [str(Path(os.environ['BIN']) / 'llama-server'), '-m', model['path'], '--host', '127.0.0.1',
            '--port', str(port), '-np', '1', '--seed', str(seed)] + args


def start(server, out, monitor_log, env=None):
    """env: the model's own settings from models.json, on top of the sourced release profile."""
    cmd = [sys.executable, str(WRAPPER), '--prefix', str(out / 'server'), '--monitor-log', str(monitor_log),
           '--interval', '2', '--'] + server
    return subprocess.Popen(cmd, start_new_session=True, env={**os.environ, **(env or {})})


def stop(harness):
    # Stop only the server: the wrapper then writes its monitor summary and exits by itself.
    for pid in children(harness.pid):
        if Path(f'/proc/{pid}/comm').read_text().strip() == 'llama-server':
            os.kill(pid, signal.SIGINT)
    try:
        harness.wait(timeout=60)
    except subprocess.TimeoutExpired:
        os.killpg(harness.pid, signal.SIGKILL)


def git_commit():
    return subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--short', 'HEAD'],
                          capture_output=True, text=True).stdout.strip()
