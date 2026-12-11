"""Deterministic execution summaries."""

from __future__ import annotations

from collections.abc import Iterable

from feature_builder.verification.results import VerificationResult


def verification_summary(results: Iterable[VerificationResult]) -> dict[str, object]:
    """Summarize verification without relying on agent-reported outcomes."""
    checks = list(results)
    required = [result for result in checks if result.required]
    return {
        "checks": len(checks),
        "passed": sum(result.passed for result in checks),
        "failed": [result.name for result in checks if not result.passed],
        "required_passed": all(result.passed for result in required),
    }

