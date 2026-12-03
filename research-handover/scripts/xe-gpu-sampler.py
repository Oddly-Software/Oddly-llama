#!/usr/bin/env python3
"""Sample Intel xe GPU utilisation and VRAM for one process, plus device-wide GT awake time.

Uses only what the xe kernel driver already exposes, with no extra packages and no root:
  * /proc/PID/fdinfo/N for every DRM file the process holds (drm-cycles-<class>,
    drm-total-cycles-<class>, drm-engine-capacity-<class>, drm-{resident,total}-vram0).
    Per-class utilisation = delta(cycles) / (delta(total-cycles) * capacity).
    Clients are de-duplicated by drm-client-id.
  * /sys/class/drm/cardN/device/tile0/gt*/gtidle/idle_residency_ms for whole-device
    awake time (not in RC6). Awake is not engine busy, and includes the desktop.

Never launches a workload. Stops when the PID exits or is reused. Peak VRAM is the
maximum over samples, so a transient shorter than the interval can be missed.
"""
import argparse
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

KIB = 1024
UNIT = {'KiB': KIB, 'MiB': KIB ** 2, 'GiB': KIB ** 3}


def parse_size(text):
    parts = text.split()
    return int(parts[0]) * UNIT.get(parts[1], 1) if len(parts) == 2 else int(parts[0])


def read_clients(pid):
    """Return {client_id: fdinfo dict} for every xe DRM file of the process."""
    clients = {}
    fd_dir = Path(f'/proc/{pid}/fd')
    for fd in fd_dir.iterdir():
        try:
            if not os.readlink(fd).startswith('/dev/dri/'):
                continue
            text = Path(f'/proc/{pid}/fdinfo/{fd.name}').read_text()
        except OSError:
            continue
        info = dict(line.split(':\t', 1) for line in text.splitlines() if ':\t' in line)
        if info.get('drm-driver') != 'xe' or 'drm-client-id' not in info:
            continue
        clients[info['drm-client-id']] = info
    return clients


def summarise(clients):
    cycles, total, capacity = {}, {}, {}
    vram_resident = vram_total = 0
    for info in clients.values():
        for key, value in info.items():
            m = re.fullmatch(r'drm-(cycles|total-cycles|engine-capacity)-(\w+)', key)
            if m:
                kind, cls = m.groups()
                target = {'cycles': cycles, 'total-cycles': total, 'engine-capacity': capacity}[kind]
                if kind == 'cycles':
                    target[cls] = target.get(cls, 0) + int(value)
                elif kind == 'total-cycles':
                    target[cls] = max(target.get(cls, 0), int(value))
                else:
                    target[cls] = int(value)
        vram_resident += parse_size(info.get('drm-resident-vram0', '0'))
        vram_total += parse_size(info.get('drm-total-vram0', '0'))
    return cycles, total, capacity, vram_resident, vram_total


def read_gt_idle(card):
    out = {}
    for gt in sorted(Path(f'/sys/class/drm/{card}/device/tile0').glob('gt*')):
        try:
            out[gt.name] = int((gt / 'gtidle' / 'idle_residency_ms').read_text())
        except (OSError, ValueError):
            pass
    return out


def start_ticks(pid):
    text = Path(f'/proc/{pid}/stat').read_text()
    fields = text[text.rfind(')') + 2:].split()
    return fields[0], int(fields[19])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--pid', type=int, required=True)
    parser.add_argument('--interval', type=float, default=1.0)
    parser.add_argument('--card', default='card0')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.pid <= 0 or args.interval <= 0:
        parser.error('pid and interval must be positive')
    identity = None
    prev = None
    with args.output.open('x', encoding='utf-8') as out:
        while True:
            try:
                state, ticks = start_ticks(args.pid)
                if state in ('Z', 'X'):
                    break
                if identity is None:
                    identity = ticks
                elif ticks != identity:
                    raise RuntimeError('PID was reused; sampling stopped')
                clients = read_clients(args.pid)
            except (FileNotFoundError, ProcessLookupError):
                break
            now = time.monotonic()
            gt_idle = read_gt_idle(args.card)
            cycles, total, capacity, vres, vtot = summarise(clients)
            util = {}
            gt_awake = {}
            if prev is not None:
                for cls, c in cycles.items():
                    dt = total.get(cls, 0) - prev['total'].get(cls, 0)
                    dc = c - prev['cycles'].get(cls, 0)
                    if dt > 0 and cls in prev['cycles']:
                        util[cls] = round(100.0 * dc / (dt * capacity.get(cls, 1)), 2)
                wall_ms = (now - prev['time']) * 1000.0
                for gt, idle in gt_idle.items():
                    if gt in prev['gt_idle'] and wall_ms > 0:
                        awake = 100.0 * (1.0 - (idle - prev['gt_idle'][gt]) / wall_ms)
                        gt_awake[gt] = round(min(100.0, max(0.0, awake)), 2)
            record = {
                'timestamp_utc': datetime.now(timezone.utc).isoformat(), 'pid': args.pid,
                'process_start_ticks': identity, 'drm_clients': len(clients),
                'process_engine_util_percent': util or None,
                'process_vram_resident_bytes': vres, 'process_vram_total_bytes': vtot,
                'device_gt_awake_percent': gt_awake or None,
                'interval_seconds': None if prev is None else round(now - prev['time'], 3),
            }
            out.write(json.dumps(record) + '\n')
            out.flush()
            prev = {'time': now, 'cycles': cycles, 'total': total, 'gt_idle': gt_idle}
            time.sleep(args.interval)


if __name__ == '__main__':
    main()
