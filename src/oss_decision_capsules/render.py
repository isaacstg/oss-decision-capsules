from __future__ import annotations

import json

from .capsule import DecisionCapsule


def render_json(capsule: DecisionCapsule) -> str:
    payload = capsule.normalized()
    payload["digest"] = capsule.digest()
    payload["checklist"] = list(capsule.checklist())
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def render_markdown(capsule: DecisionCapsule) -> str:
    lines = [
        f"# Decision Capsule: {capsule.subject}",
        "",
        f"- Repository: `{capsule.repo}`",
        f"- Decision: `{capsule.decision}`",
        f"- Digest: `{capsule.digest()}`",
        f"- Created: `{capsule.created_at}`",
        "",
        "## Rationale",
        "",
        capsule.rationale or "No rationale supplied.",
        "",
        "## Evidence",
        "",
    ]
    lines.extend(f"- {item}" for item in capsule.evidence) if capsule.evidence else lines.append("- None")
    lines.extend(["", "## Risk Tags", ""])
    lines.extend(f"- `{risk}`" for risk in capsule.risks) if capsule.risks else lines.append("- None")
    lines.extend(["", "## Next Actions", ""])
    lines.extend(f"- {item}" for item in capsule.next_actions) if capsule.next_actions else lines.append("- None")
    lines.extend(["", "## Human Review Checklist", ""])
    lines.extend(f"- [ ] {item}" for item in capsule.checklist())
    return "\n".join(lines) + "\n"
