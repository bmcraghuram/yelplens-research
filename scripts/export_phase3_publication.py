"""Bounded stdlib-only transfer of already reviewed publication files."""
import argparse
import base64
import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path')
    parser.add_argument('offset', type=int)
    parser.add_argument('--size', type=int, default=90000)
    args = parser.parse_args()
    manifest = json.loads((root/'runs/phase3/portfolio_upload_manifest.json').read_text(encoding='utf-8'))
    allowed = {row['path']: row for row in manifest['files']}
    if args.path not in allowed or not 0 < args.size <= 90000 or args.offset < 0:
        raise ValueError('Only bounded reads of reviewed publication files are allowed')
    source = (root/args.path).resolve()
    if not source.is_relative_to((root/'portfolio/phase3').resolve()):
        raise ValueError('Publication path escaped its reviewed directory')
    if source.stat().st_size != allowed[args.path]['bytes']:
        raise ValueError('Reviewed file size changed')
    with source.open('rb') as stream:
        stream.seek(args.offset)
        raw = stream.read(args.size)
    print(json.dumps({'path': args.path, 'offset': args.offset, 'bytes': len(raw), 'base64': base64.b64encode(raw).decode('ascii')}))


if __name__ == '__main__':
    main()
