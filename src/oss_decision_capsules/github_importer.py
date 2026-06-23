from __future__ import annotations

from typing import Any

LABEL_RISK_MAP = {
    "security": "security",
    "vulnerability": "security",
    "release": "release",
    "breaking-change": "compatibility",
    "breaking": "compatibility",
    "compatibility": "compatibility",
    "docs": "docs",
    "documentation": "docs",
    "performance": "performance",
    "perf": "performance",
    "privacy": "privacy",
    "governance": "governance",
}


def _label_name(label: Any) -> str:
    if isinstance(label, dict):
        return str(label.get("name", "")).strip().lower()
    return str(label).strip().lower()


def _labels(payload: dict[str, Any]) -> list[str]:
    return [label for label in (_label_name(item) for item in payload.get("labels", [])) if label]


def _risk_tags(labels: list[str]) -> list[str]:
    risks: list[str] = []
    for label in labels:
        risk = LABEL_RISK_MAP.get(label)
        if risk and risk not in risks:
            risks.append(risk)
    return risks


def _item_kind(payload: dict[str, Any]) -> str:
    explicit_type = str(payload.get("type", "")).strip().lower()
    if explicit_type in {"pr", "pull_request"}:
        return "PR"
    if explicit_type == "issue":
        return "Issue"
    if "pull_request" in payload or payload.get("draft") is not None:
        return "PR"
    return "Issue"


def capsule_from_github_export(
    payload: dict[str, Any],
    repo: str,
    decision: str = "defer",
) -> dict[str, Any]:
    labels = _labels(payload)
    kind = _item_kind(payload)
    number = payload.get("number", "unknown")
    title = str(payload.get("title", "Untitled GitHub item")).strip()
    html_url = str(payload.get("html_url") or payload.get("url") or "").strip()

    evidence = [html_url] if html_url else []
    evidence.extend(f"label:{label}" for label in labels)

    next_actions = [
        "Review imported context and replace the draft rationale with a maintainer-owned decision.",
        "Confirm evidence links and risk tags before posting or committing the capsule.",
    ]

    return {
        "repo": repo,
        "subject": f"{kind} #{number}: {title}",
        "decision": decision,
        "rationale": "Imported from GitHub metadata. A maintainer should replace this draft rationale before treating the capsule as reviewed.",
        "evidence": evidence,
        "risks": _risk_tags(labels),
        "next_actions": next_actions,
        "created_at": payload.get("updated_at") or payload.get("created_at"),
    }
