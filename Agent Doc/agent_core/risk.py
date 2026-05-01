"""Passive risk classification helpers for OmniForge."""
from __future__ import annotations

import re
from typing import Iterable

HIGH_RISK_PATTERNS: tuple[str, ...] = (
    r"\b(delete|remove|wipe|format|rm)\b",
    r"\brm\s+-rf\b",
    r"\boverwrite\b",
    r"\b(drop|truncate|alter table|update table|database modification)\b",
    r"\b(deploy|production)\b",
    r"\b(credentials?|password|token|secret|api\s*key)\b",
    r"\b(chmod|chown|permissions?)\b",
    r"\b(payment|charge|refund|transfer)\b",
    r"\b(send\s+(email|message))\b",
    r"\b(bulk|mass)\b",
    r"\b(network\s*scan|nmap)\b",
    r"\b(pip\s+install|pip\s+uninstall|apt\s+install|apt\s+remove|npm\s+-g)\b",
)


def _contains_pattern(text: str, patterns: Iterable[str]) -> bool:
    lowered = text.lower()
    return any(re.search(pattern, lowered) for pattern in patterns)


def classify_risk(user_request: str) -> str:
    """Classify obvious risk from user text.

    Returns:
        "requires_approval" for obvious high-risk categories; else "low_risk".
    """
    if _contains_pattern(user_request, HIGH_RISK_PATTERNS):
        return "requires_approval"
    return "low_risk"


def command_requires_approval(command: str, args=None) -> bool:
    """Classify whether command intent should require approval.

    This helper is passive and does not execute commands.
    """
    parts = [command or ""]
    if args is None:
        pass
    elif isinstance(args, (list, tuple)):
        parts.extend(str(a) for a in args)
    else:
        parts.append(str(args))
    text = " ".join(parts)
    return classify_risk(text) == "requires_approval"
