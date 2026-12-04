"""Run explicitly selected, resumable Phase 3 stages."""
import argparse
import importlib


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['dashboard', 'audit', 'neutral', 'retrospective', 'verify', 'topics', 'temporal_topics', 'assessment'])
    args = parser.parse_args()
    module = importlib.import_module('yelplens.phase3.' + args.stage)
    if args.stage == 'dashboard':
        module.serve()
    elif hasattr(module, 'run'):
        module.run()
    else:
        parser.error('This module requires its documented dedicated command.')


if __name__ == '__main__':
    main()
