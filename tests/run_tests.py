from __future__ import annotations

import json
import tempfile
from pathlib import Path

from oss_decision_capsules.capsule import DecisionCapsule
from oss_decision_capsules.capsule import validate_payload_shape
from oss_decision_capsules.cli import main
from oss_decision_capsules.github_importer import capsule_from_github_export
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


def test_github_importer_creates_draft_capsule():
    capsule = capsule_from_github_export(
        {
            "number": 18,
            "title": "Harden workflow permissions",
            "html_url": "https://github.com/isaacstg/oss-decision-capsules/pull/18",
            "pull_request": {},
            "labels": [{"name": "security"}, {"name": "release"}],
            "updated_at": "2026-06-23T19:50:00Z",
        },
        repo="isaacstg/oss-decision-capsules",
        decision="needs-security-review",
    )

    assert capsule["subject"] == "PR #18: Harden workflow permissions"
    assert capsule["decision"] == "needs-security-review"
    assert capsule["risks"] == ["security", "release"]


def test_cli_imports_github_export(tmp_path=None):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        source = root / "github-item.json"
        output = root / "capsule.json"
        source.write_text(
            json.dumps(
                {
                    "number": 7,
                    "title": "Document release process",
                    "html_url": "https://github.com/isaacstg/oss-decision-capsules/issues/7",
                    "labels": [{"name": "documentation"}],
                    "updated_at": "2026-06-23T19:51:00Z",
                }
            ),
            encoding="utf-8",
        )

        assert (
            main(
                [
                    str(source),
                    "--from-github-export",
                    "--repo",
                    "isaacstg/oss-decision-capsules",
                    "--output",
                    str(output),
                ]
            )
            == 0
        )
        assert "Issue #7: Document release process" in output.read_text(encoding="utf-8")


if __name__ == "__main__":
    test_capsule_digest_is_stable()
    test_markdown_contains_human_checklist()
    test_cli_writes_markdown()
    test_validation_reports_missing_required_fields()
    test_cli_check_mode_accepts_valid_capsule()
    test_github_importer_creates_draft_capsule()
    test_cli_imports_github_export()
    print("ok")
