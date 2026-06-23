# Use Cases

OSS Decision Capsules works best when a maintainer needs to preserve the reasoning behind a decision, not just the final outcome.

## Pull request review

Use a capsule when a change is correct in spirit but needs a narrower scope, more tests, a migration note, or a security review before merge.

Useful fields:

- `decision`: `request-changes`, `accept`, or `defer`
- `risks`: `compatibility`, `security`, `performance`, or `release`
- `evidence`: pull request URL, relevant files, benchmark notes, linked issue

## Release readiness

Use a capsule to record why a release is ready to ship or why it should wait.

Useful fields:

- `decision`: `ship` or `defer`
- `risks`: `release`, `compatibility`, or `docs`
- `next_actions`: publish notes, update migration guide, wait for a fix

## Security-sensitive maintenance

Use a capsule to record public-safe coordination details while keeping sensitive exploit details out of public issues.

Useful fields:

- `decision`: `needs-security-review`
- `risks`: `security`, `privacy`
- `evidence`: private advisory reference, affected subsystem, reproduction status

## Governance decisions

Use a capsule to explain project-level decisions such as changing support windows, dropping a runtime, or introducing a new maintainer policy.

Useful fields:

- `decision`: `accept`, `reject`, or `defer`
- `risks`: `governance`, `compatibility`, or `docs`
- `evidence`: discussion URL, policy file, release plan
