#!/usr/bin/env python3
"""Run one workload under the live kernel monitor with GPU and CPU samplers attached.

Writes <prefix>.log (workload output), <prefix>-gpu.jsonl, <prefix>-cpu.jsonl and
<prefix>-summary.json. Exits 3 and kills the workload if a GPU reset/hang signature
appears in the kernel monitor log, or 4 if the monitor is not live.
"""
import argparse
import json
import re
import shlex
import signal
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESET = re.compile(r'GPU HANG|GPU.*(?:reset|wedged)|(?:reset|wedged).*GPU|GT.*reset|reset.*GT|'
                   r'xe.*(?:hang|reset|wedged|fault)|(?:hang|reset|wedged).*xe|'
                   r'engine.*reset|reset.*engine|llama.*segfault', re.I)


def monitor_live(path):
    out = subprocess.run(['pgrep', '-f', 'journalctl -kf'], capture_output=True, text=True)
    return out.returncode == 0 and path.is_file()


def summarise(gpu, cpu):
    def series(rows, key, sub=None):
        vals = []
        for r in rows:
            v = r.get(key)
            if sub is not None:
                v = v.get(sub) if isinstance(v, dict) else None
            if isinstance(v, (int, float)):
                vals.append(v)
        return vals

    def stats(vals):
        if not vals:
            return None
        return {'n': len(vals), 'mean': round(statistics.fmean(vals), 2), 'max': round(max(vals), 2),
                'median': round(statistics.median(vals), 2)}

    ccs = series(gpu, 'process_engine_util_percent', 'ccs')
    active = [v for v in ccs if v > 1.0]
    vram = series(gpu, 'process_vram_resident_bytes')
    return {
        'gpu_samples': len(gpu), 'cpu_samples': len(cpu),
        'ccs_busy_percent': stats(ccs), 'ccs_busy_percent_active_samples': stats(active),
        'bcs_busy_percent': stats(series(gpu, 'process_engine_util_percent', 'bcs')),
        'vram_resident_peak_mib': round(max(vram) / 2**20, 1) if vram else None,
        'vram_resident_final_mib': round(vram[-1] / 2**20, 1) if vram else None,
        'cpu_percent_one_core': stats(series(cpu, 'cpu_percent_one_core')),
        'rss_peak_mib': round(max(series(cpu, 'rss_bytes')) / 2**20, 1) if cpu else None,
        'rss_anon_peak_mib': round(max(series(cpu, 'rssanon_bytes')) / 2**20, 1) if series(cpu, 'rssanon_bytes') else None,
        'swap_peak_mib': round(max(series(cpu, 'vmswap_bytes')) / 2**20, 1) if series(cpu, 'vmswap_bytes') else None,
    }


def read_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prefix', type=Path, required=True)
    p.add_argument('--monitor-log', type=Path, required=True)
    p.add_argument('--interval', type=float, default=0.5)
    p.add_argument('cmd', nargs=argparse.REMAINDER)
    a = p.parse_args()
    cmd = a.cmd[1:] if a.cmd and a.cmd[0] == '--' else a.cmd
    if not cmd:
        p.error('no command')
    if not monitor_live(a.monitor_log):
        print('kernel monitor not live', file=sys.stderr)
        return 4
    mon = a.monitor_log.open('r', errors='replace')
    mon.seek(0, 2)
    gpu_out, cpu_out = Path(f'{a.prefix}-gpu.jsonl'), Path(f'{a.prefix}-cpu.jsonl')
    started = datetime.now(timezone.utc).isoformat()
    t0 = time.monotonic()
    with open(f'{a.prefix}.log', 'x') as log:
        log.write(f'# cmd: {shlex.join(cmd)}\n# start_utc: {started}\n')
        log.flush()
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
        samplers = [
            subprocess.Popen([sys.executable, str(HERE / 'xe-gpu-sampler.py'), '--pid', str(proc.pid),
                              '--interval', str(a.interval), '--output', str(gpu_out)]),
            subprocess.Popen([sys.executable, str(HERE / 'v03d3c-process-cpu.py'), '--pid', str(proc.pid),
                              '--interval', str(a.interval), '--output', str(cpu_out)]),
        ]
        kernel_hits = []
        monitor_lost = False
        while proc.poll() is None:
            for line in mon.readlines():
                if RESET.search(line):
                    kernel_hits.append(line.strip())
            if kernel_hits:
                proc.send_signal(signal.SIGTERM)
                break
            if not monitor_live(a.monitor_log):
                monitor_lost = True
                proc.send_signal(signal.SIGTERM)
                break
            time.sleep(0.5)
        rc = proc.wait()
        time.sleep(1.0)
        kernel_hits += [l.strip() for l in mon.readlines() if RESET.search(l)]
        for s in samplers:
            try:
                s.wait(timeout=5)
            except subprocess.TimeoutExpired:
                s.kill()
        log.write(f'\n# exit: {rc}\n')
    summary = {'cmd': cmd, 'start_utc': started, 'wall_seconds': round(time.monotonic() - t0, 1),
               'exit_code': rc, 'kernel_reset_lines': kernel_hits, 'monitor_lost': monitor_lost,
               'sample_interval_seconds': a.interval}
    summary.update(summarise(read_jsonl(gpu_out), read_jsonl(cpu_out)))
    Path(f'{a.prefix}-summary.json').write_text(json.dumps(summary, indent=1) + '\n')
    print(json.dumps({k: summary[k] for k in ('exit_code', 'wall_seconds', 'vram_resident_peak_mib',
                                              'ccs_busy_percent', 'kernel_reset_lines')}))
    if kernel_hits:
        return 3
    if monitor_lost:
        return 4
    return 0 if rc == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
