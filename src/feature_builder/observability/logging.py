"""Structured JSON logging setup."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any

from feature_builder.security.redaction import redact_secrets


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "severity": record.levelname,
            "event": redact_secrets(record.getMessage()),
            "logger": record.name,
        }
        for key in ("project_id", "feature_id", "execution_id", "stage", "duration"):
            if hasattr(record, key):
                payload[key] = getattr(record, key)
        return json.dumps(payload, sort_keys=True)


def configure_json_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)

