from __future__ import annotations

import json
import tempfile
from pathlib import Path

from oss_decision_capsules.capsule import DecisionCapsule
from oss_decision_capsules.capsule import validate_payload_shape
from oss_decision_capsules.cli import main
from oss_decision_capsules.render import render_markdown


def sample_payload():
    return {
        "repo": "isaacstg/oss-decision-capsules",
        "subject": "PR #1",
        "decision": "request-changes",
        "rationale": "Needs a clearer release boundary.",
        "evidence": ["https://example.test/pr/1"],
        "risks": ["release"],
        "next_actions": ["Split release work from refactor"],
        "created_at": "2026-06-23T19:30:00+02:00",
    }


def test_capsule_digest_is_stable():
    first = DecisionCapsule.from_payload(sample_payload())
    second = DecisionCapsule.from_payload(sample_payload())
    assert first.digest() == second.digest()


def test_markdown_contains_human_checklist():
    capsule = DecisionCapsule.from_payload(sample_payload())
    markdown = render_markdown(capsule)
    assert "Human Review Checklist" in markdown
    assert "Release notes or migration notes" in markdown


def test_cli_writes_markdown():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        source = root / "capsule.json"
        output = root / "capsule.md"
        source.write_text(json.dumps(sample_payload()), encoding="utf-8")
        assert main([str(source), "--markdown", "--output", str(output)]) == 0
        assert "Decision Capsule" in output.read_text(encoding="utf-8")


def test_validation_reports_missing_required_fields():
    errors = validate_payload_shape({"decision": "ship"})
    assert "Missing required field: repo" in errors
    assert "Missing required field: rationale" in errors


def test_cli_check_mode_accepts_valid_capsule():
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / "capsule.json"
        source.write_text(json.dumps(sample_payload()), encoding="utf-8")
        assert main([str(source), "--check"]) == 0


if __name__ == "__main__":
    test_capsule_digest_is_stable()
    test_markdown_contains_human_checklist()
    test_cli_writes_markdown()
    test_validation_reports_missing_required_fields()
    test_cli_check_mode_accepts_valid_capsule()
    print("ok")
