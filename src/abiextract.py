'''Command line entry point for the ABI selector extractor.'''

import argparse
import json
import sys

from abi_core import AbiError, collect, load_abi


def build_parser():
    parser = argparse.ArgumentParser(
        prog='abiextract',
        description='Print function selectors and event topics from an ABI JSON file.',
    )
    parser.add_argument('abi', help='path to an ABI JSON file')
    parser.add_argument('--selectors', action='store_true', help='only list function selectors')
    parser.add_argument('--events', action='store_true', help='only list event topics')
    parser.add_argument('--errors', action='store_true', help='include custom error selectors')
    parser.add_argument('--json', action='store_true', dest='as_json', help='emit a JSON array')
    return parser


def wanted_kinds(args):
    '''Pick the ABI entry kinds requested by the flags.'''
    chosen = []
    if args.selectors:
        chosen.append('function')
    if args.events:
        chosen.append('event')
    if args.errors:
        chosen.append('error')
    return tuple(chosen) if chosen else ('function', 'event')


def format_rows(rows):
    '''Render rows as "digest  signature" lines.'''
    lines = []
    for row in rows:
        digest = row.get('selector') or row.get('topic')
        lines.append(digest + '  ' + row['signature'])
    return lines


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        document = load_abi(args.abi)
        rows = collect(document, wanted_kinds(args))
    except (AbiError, OSError) as exc:
        print('abiextract: ' + str(exc), file=sys.stderr)
        return 1
    if args.as_json:
        print(json.dumps(rows, indent=2))
    else:
        for line in format_rows(rows):
            print(line)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
