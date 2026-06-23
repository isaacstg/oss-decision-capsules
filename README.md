# OSS Decision Capsules

OSS Decision Capsules is a tiny, portable format and CLI for recording maintainer decisions in open source projects.

[![CI](https://github.com/isaacstg/oss-decision-capsules/actions/workflows/ci.yml/badge.svg)](https://github.com/isaacstg/oss-decision-capsules/actions/workflows/ci.yml)

Instead of only summarizing an issue or pull request, it creates a small "decision capsule" that captures:

- the maintenance decision being considered
- evidence and links used by the maintainer
- risk tags such as security, release, compatibility, governance, or docs
- a human review checklist
- a stable digest of the capsule contents
- a schema-backed validity check
- Markdown and JSON output that can be committed to a repo, attached to a release, or pasted into an issue

The goal is to make assisted maintainership more auditable. Automation can help draft summaries, identify missing checks, and propose next actions, but the maintainer still owns the final decision record.

## Why this is different

Most maintainer automation tries to label, summarize, or close work items. OSS Decision Capsules focuses on the moment where a maintainer makes a judgment: accept, reject, defer, request changes, mark security-sensitive, or ship in a release. That decision often disappears into comments, chats, and memory. Capsules preserve the reasoning in a lightweight format.

## Install

```bash
python -m pip install .
```

## Quick start

```bash
PYTHONPATH=src python -m oss_decision_capsules examples/capsule-input.json --markdown
```

Validate a capsule without rendering it:

```bash
PYTHONPATH=src python -m oss_decision_capsules examples/capsule-input.json --check
```

Create a draft capsule from exported GitHub issue or pull request JSON:

```bash
PYTHONPATH=src python -m oss_decision_capsules examples/github-pr-export.json \
  --from-github-export \
  --repo isaacstg/oss-decision-capsules \
  --decision needs-security-review \
  --markdown
```

## Example

```json
{
  "repo": "isaacstg/oss-decision-capsules",
  "subject": "PR #18: Harden workflow permissions",
  "decision": "request-changes",
  "rationale": "The workflow hardening is directionally correct, but the release job still needs package publishing permissions documented explicitly.",
  "evidence": [
    "https://github.com/isaacstg/oss-decision-capsules/pull/18",
    "SECURITY.md#workflow-permissions"
  ],
  "risks": ["security", "release"],
  "next_actions": [
    "Ask contributor to split publish permission into a separate job",
    "Add regression test for read-only default permissions"
  ]
}
```

## Roadmap

- schema-aware editor integrations
- GitHub issue and pull request API importer
- assisted rationale drafting
- release decision bundles
- security-sensitive decision template
- CODEOWNERS-aware review checklist
- signed capsule export

## License

MIT
