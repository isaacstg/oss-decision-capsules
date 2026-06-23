from __future__ import annotations

import argparse
import json
from pathlib import Path

from .capsule import DecisionCapsule
from .render import render_json, render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="oss-capsule",
        description="Create a portable maintainer decision capsule from JSON input.",
    )
    parser.add_argument("input", type=Path, help="Path to a decision capsule JSON file.")
    parser.add_argument("--markdown", action="store_true", help="Render Markdown instead of normalized JSON.")
    parser.add_argument("--output", type=Path, help="Optional output path.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    capsule = DecisionCapsule.from_payload(json.loads(args.input.read_text(encoding="utf-8")))
    rendered = render_markdown(capsule) if args.markdown else render_json(capsule)
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0
