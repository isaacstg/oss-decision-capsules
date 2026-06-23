# Capsule Format

A capsule is a small JSON object. The CLI can render it as normalized JSON or as Markdown for issue comments, release notes, or repository documentation.

## Required fields

- `repo`: repository identifier, usually `owner/name`
- `subject`: issue, pull request, release, or governance item being decided
- `decision`: one of `accept`, `reject`, `defer`, `request-changes`, `needs-security-review`, or `ship`
- `rationale`: short maintainer-owned reasoning

## Optional fields

- `evidence`: links, files, logs, or references used to make the decision
- `risks`: one or more of `security`, `release`, `compatibility`, `governance`, `docs`, `performance`, or `privacy`
- `next_actions`: concrete follow-up actions
- `created_at`: ISO 8601 timestamp

## Digest

The CLI adds a 16-character SHA-256 digest prefix to rendered output. The digest is not a signature. It is a lightweight way to tell whether a capsule changed after review.

## Schema

The canonical schema lives at:

```text
schema/decision-capsule.schema.json
```

## GitHub export importer

The CLI can turn a GitHub issue or pull request JSON export into a draft capsule:

```bash
PYTHONPATH=src python -m oss_decision_capsules examples/github-pr-export.json \
  --from-github-export \
  --repo isaacstg/oss-decision-capsules \
  --decision needs-security-review \
  --markdown
```

The importer preserves the item URL, labels, title, and updated timestamp. It maps known labels such as `security`, `release`, `documentation`, and `performance` into capsule risk tags.
