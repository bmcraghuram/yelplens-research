"""Show actual local worker activity and completed evidence, without reading reviews."""
from __future__ import annotations
import argparse
import datetime as dt
import json
import os
import time
import psutil
from yelplens.common import ROOT, write_json


def snapshot():
    workers = []
    for process in psutil.process_iter(['pid', 'name', 'cmdline', 'create_time']):
        try:
            command = process.info['cmdline'] or []
            if process.pid == os.getpid() or not (process.info['name'] or '').lower().startswith('python'):
                continue
            if not any('yelplens.phase3.' in part or part.startswith('scripts/phase3_') for part in command):
                continue
            if any('phase3_status.py' in part for part in command):
                continue
            cpu = process.cpu_times()
            workers.append({'pid': process.pid, 'command': command[1:], 'cpu_seconds': cpu.user + cpu.system, 'status': process.status(), 'rss_mib': process.memory_info().rss / 1048576})
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    output = ROOT / 'research/results/phase3'
    names = ['e5_adaptation_development', 'bge_adaptation_development', 'bge_adapted_predictions_ready', 'full_topic_benchmark', 'advanced_temporal_topics', 'business_encoder_sensitivity', 'final_assessment', 'final_independent_verification']
    return {'utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'workers': workers, 'completed': {name: (output / (name + '.json')).exists() for name in names}, 'note': 'Queue supervisors spend most time waiting. Compare CPU seconds across snapshots to establish worker progress; running status alone does not prove progress.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--watch', action='store_true')
    args = parser.parse_args()
    while True:
        state = snapshot()
        write_json(ROOT / 'runs/phase3/live_status.json', state)
        print(json.dumps(state, indent=2), flush=True)
        if not args.watch or state['completed']['final_independent_verification']:
            break
        time.sleep(15)


if __name__ == '__main__':
    main()
