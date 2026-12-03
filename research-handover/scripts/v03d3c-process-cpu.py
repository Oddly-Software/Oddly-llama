#!/usr/bin/env python3
"""Sample a single process's CPU time and RSS; never launches a workload."""
import argparse
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path


def read_stat(pid):
    text = Path(f'/proc/{pid}/stat').read_text()
    fields = text[text.rfind(')') + 2:].split()
    return {'state': fields[0], 'ticks': int(fields[11]) + int(fields[12]),
            'start_ticks': int(fields[19]), 'rss_pages': int(fields[21])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pid', type=int, required=True)
    parser.add_argument('--interval', type=float, default=2.0)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.pid <= 0 or args.interval <= 0:
        parser.error('pid and interval must be positive')
    ticks_per_second = os.sysconf('SC_CLK_TCK')
    page_bytes = os.sysconf('SC_PAGE_SIZE')
    previous = None
    identity = None
    with args.output.open('x', encoding='utf-8') as out:
        while True:
            try:
                sample = read_stat(args.pid)
            except FileNotFoundError:
                break
            if sample['state'] in ('Z', 'X'):
                break
            if identity is None:
                identity = sample['start_ticks']
            elif sample['start_ticks'] != identity:
                raise RuntimeError('PID was reused; sampling stopped')
            now = time.monotonic()
            cpu_percent = None
            if previous is not None:
                delta = now - previous['time']
                if delta > 0:
                    cpu_percent = 100.0 * (sample['ticks'] - previous['ticks']) / ticks_per_second / delta
            record = {'timestamp_utc': datetime.now(timezone.utc).isoformat(), 'pid': args.pid,
                      'process_start_ticks': identity, 'cpu_ticks_total': sample['ticks'],
                      'cpu_percent_one_core': cpu_percent, 'rss_bytes': sample['rss_pages'] * page_bytes,
                      'interval_seconds': None if previous is None else now - previous['time']}
            try:
                status = Path(f'/proc/{args.pid}/status').read_text()
                for key in ('RssAnon', 'RssFile', 'VmSwap'):
                    for line in status.splitlines():
                        if line.startswith(key + ':'):
                            record[key.lower() + '_bytes'] = int(line.split()[1]) * 1024
            except OSError:
                pass
            out.write(json.dumps(record) + '\n')
            out.flush()
            previous = {'time': now, 'ticks': sample['ticks']}
            time.sleep(args.interval)


if __name__ == '__main__':
    main()
