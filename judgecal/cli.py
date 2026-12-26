"""Command line: one report per file of judge verdicts."""

import argparse
import json
import sys

from .data import load_rows
from .report import report


def cmd_report(args):
    with open(args.data, encoding="utf-8") as handle:
        raw = json.load(handle)
    if not isinstance(raw, list):
        raise SystemExit("%s must hold a JSON list of rows" % args.data)
    print(report(args.name or args.data, load_rows(raw)).describe())
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="judge-calibration",
        description="Measure an LLM judge against human labels: agreement, kappa, calibration, position bias.",
    )
    subs = parser.add_subparsers(dest="command", required=True)
    rep = subs.add_parser("report", help="report on one file of verdicts")
    rep.add_argument("--data", required=True)
    rep.add_argument("--name", help="label for the judge in the output")
    rep.set_defaults(func=cmd_report)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
