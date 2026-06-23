from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

KNOWN_DECISIONS = {
    "accept",
    "reject",
    "defer",
    "request-changes",
    "needs-security-review",
    "ship",
}

KNOWN_RISKS = {
    "security",
    "release",
    "compatibility",
    "governance",
    "docs",
    "performance",
    "privacy",
}


def validate_payload_shape(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for field in ("repo", "subject", "decision", "rationale"):
        if not str(payload.get(field, "")).strip():
            errors.append(f"Missing required field: {field}")

    decision = str(payload.get("decision", "")).strip().lower()
    if decision and decision not in KNOWN_DECISIONS:
        errors.append(f"Unknown decision '{decision}'.")

    risks = [str(risk).strip().lower() for risk in payload.get("risks", [])]
    unknown_risks = sorted(set(risks) - KNOWN_RISKS)
    if unknown_risks:
        errors.append(f"Unknown risk tags: {', '.join(unknown_risks)}")

    for field in ("evidence", "risks", "next_actions"):
        if field in payload and not isinstance(payload[field], list):
            errors.append(f"Field must be an array: {field}")

    return errors


@dataclass(frozen=True)
class DecisionCapsule:
    repo: str
    subject: str
    decision: str
    rationale: str
    evidence: tuple[str, ...]
    risks: tuple[str, ...]
    next_actions: tuple[str, ...]
    created_at: str

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "DecisionCapsule":
        errors = validate_payload_shape(payload)
        if errors:
            raise ValueError("; ".join(errors))

        decision = str(payload.get("decision", "")).strip().lower()
        risks = tuple(str(risk).strip().lower() for risk in payload.get("risks", []))
        created_at = payload.get("created_at") or datetime.now(timezone.utc).isoformat()
        return cls(
            repo=str(payload.get("repo", "")).strip(),
            subject=str(payload.get("subject", "")).strip(),
            decision=decision,
            rationale=str(payload.get("rationale", "")).strip(),
            evidence=tuple(str(item).strip() for item in payload.get("evidence", [])),
            risks=risks,
            next_actions=tuple(str(item).strip() for item in payload.get("next_actions", [])),
            created_at=str(created_at),
        )

    def normalized(self) -> dict[str, Any]:
        return {
            "repo": self.repo,
            "subject": self.subject,
            "decision": self.decision,
            "rationale": self.rationale,
            "evidence": list(self.evidence),
            "risks": list(self.risks),
            "next_actions": list(self.next_actions),
            "created_at": self.created_at,
        }

    def digest(self) -> str:
        payload = json.dumps(self.normalized(), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]

    def checklist(self) -> tuple[str, ...]:
        checks = [
            "A human maintainer has reviewed the rationale.",
            "Evidence links are reachable or reproducible.",
            "Next actions have an owner or clear destination.",
        ]
        if "security" in self.risks:
            checks.append("Security-sensitive details have been reviewed before public posting.")
        if "release" in self.risks:
            checks.append("Release notes or migration notes have been considered.")
        if self.decision == "request-changes":
            checks.append("Requested changes are specific enough for the contributor to act.")
        return tuple(checks)
