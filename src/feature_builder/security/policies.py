"""Path boundary and execution policy checks."""

from __future__ import annotations

from pathlib import Path

from feature_builder.exceptions import ConfigurationError


def require_within(path: Path, boundary: Path) -> Path:
    """Resolve and enforce a filesystem boundary, including symlink traversal."""
    resolved_boundary = boundary.expanduser().resolve(strict=True)
    resolved_path = path.expanduser().resolve(strict=False)
    if not resolved_path.is_relative_to(resolved_boundary):
        raise ConfigurationError(f"Path {resolved_path} is outside {resolved_boundary}")
    return resolved_path


def ensure_distinct_repositories(target: Path, legacy: Path | None) -> None:
    """Reject legacy references that resolve to the writable target repository."""
    if legacy is not None and legacy.expanduser().resolve() == target.expanduser().resolve():
        raise ConfigurationError("Legacy repository must not be the writable target")

