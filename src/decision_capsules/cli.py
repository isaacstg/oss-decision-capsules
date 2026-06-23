from __future__ import annotations

import argparse
import json
from pathlib import Path

from .capsule import DecisionCapsule
from .capsule import validate_payload_shape
from .github_importer import capsule_from_github_export
from .render import render_json, render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="decision-capsule",
        description="Create a portable maintainer decision capsule from JSON input.",
    )
    parser.add_argument("input", type=Path, help="Path to a decision capsule JSON file.")
    parser.add_argument(
        "--from-github-export",
        action="store_true",
        help="Treat input as GitHub issue or pull request JSON and create a draft capsule.",
    )
    parser.add_argument("--repo", help="Repository owner/name for imported GitHub exports.")
    parser.add_argument(
        "--decision",
        default="defer",
        help="Decision value to use for imported GitHub exports. Defaults to defer.",
    )
    parser.add_argument("--markdown", action="store_true", help="Render Markdown instead of normalized JSON.")
    parser.add_argument("--check", action="store_true", help="Validate the input capsule and exit.")
    parser.add_argument("--output", type=Path, help="Optional output path.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    if args.from_github_export:
        if not args.repo:
            print("--repo is required with --from-github-export")
            return 1
        payload = capsule_from_github_export(payload, repo=args.repo, decision=args.decision)

    if args.check:
        errors = validate_payload_shape(payload)
        if errors:
            for error in errors:
                print(error)
            return 1
        print("ok")
        return 0

    capsule = DecisionCapsule.from_payload(payload)
    rendered = render_markdown(capsule) if args.markdown else render_json(capsule)
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0
