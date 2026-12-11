"""Safe execution artifact directory management."""

from __future__ import annotations

import re
from pathlib import Path

from feature_builder.exceptions import ConfigurationError
from feature_builder.security.redaction import redact_secrets


class ArtifactStore:
    def __init__(self, root: Path) -> None:
        self.root = root.expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def execution_directory(self, execution_id: str) -> Path:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", execution_id):
            raise ConfigurationError("Invalid execution identifier")
        destination = (self.root / execution_id).resolve()
        if not destination.is_relative_to(self.root):
            raise ConfigurationError("Artifact path escapes configured root")
        destination.mkdir(parents=True, exist_ok=True)
        return destination

    def write_text(self, execution_id: str, name: str, content: str) -> Path:
        if Path(name).name != name or name in {".", ".."}:
            raise ConfigurationError("Artifact name must be a plain filename")
        directory = self.execution_directory(execution_id)
        target = directory / name
        target.write_text(redact_secrets(content), encoding="utf-8")
        return target

