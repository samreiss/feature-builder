"""Conservative redaction helpers for logs and captured command output."""

from __future__ import annotations

import re

_PATTERNS = (
    re.compile(r"(?i)(authorization\s*:\s*bearer\s+)[^\s,;]+"),
    re.compile(r"(?i)(\b(?:token|password|secret|api[_-]?key)\b\s*[=:]\s*)[^\s,;]+"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
)


def redact_secrets(value: str) -> str:
    """Remove common credential forms without altering surrounding output."""
    redacted = value
    for pattern in _PATTERNS:
        if pattern.groups:
            redacted = pattern.sub(r"\1[REDACTED]", redacted)
        else:
            redacted = pattern.sub("[REDACTED]", redacted)
    return redacted

