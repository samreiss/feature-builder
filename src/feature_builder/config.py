"""YAML project configuration loading and validation."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Annotated, Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from feature_builder.exceptions import ConfigurationError

ProjectId = Annotated[str, StringConstraints(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_-]*$")]


def _expand_path(value: str) -> str:
    return os.path.expandvars(os.path.expanduser(value))


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CodexSettings(StrictModel):
    executable: str = "codex"
    timeout_seconds: int = Field(default=3600, gt=0)
    model: str | None = None
    reasoning_effort: str | None = None
    sandbox: str = "workspace-write"


class VerificationCommand(StrictModel):
    name: str
    command: list[str] = Field(min_length=1)
    timeout_seconds: int = Field(default=900, gt=0)
    required: bool = True
    working_directory: str = "."
    minimum_free_disk_mb: int = Field(default=0, ge=0)


class VerificationSettings(StrictModel):
    commands: list[VerificationCommand] = Field(default_factory=list)


class RetrySettings(StrictModel):
    implementation_attempts: int = Field(default=5, ge=0)
    review_attempts: int = Field(default=3, ge=0)
    initial_backoff_seconds: int = Field(default=60, gt=0)
    maximum_backoff_seconds: int = Field(default=3600, gt=0)


class ResourceSettings(StrictModel):
    max_concurrent_features: int = Field(default=1, ge=1)
    minimum_free_disk_mb: int = Field(default=1024, ge=0)
    exclusive_groups: list[str] = Field(default_factory=list)


class IssueSelection(StrictModel):
    approved_label: str = "ready-for-development"
    excluded_labels: list[str] = Field(default_factory=list)


class GitHubSettings(StrictModel):
    repository: str
    issue_selection: IssueSelection = Field(default_factory=IssueSelection)
    labels: dict[str, str] = Field(
        default_factory=lambda: {
            "backlog": "backlog",
            "ready": "ready-for-development",
            "in_development": "in-development",
            "in_verification": "in-verification",
            "blocked": "blocked",
            "ready_for_review": "ready-for-review",
            "completed": "completed",
        }
    )


class ArtifactSettings(StrictModel):
    root: str = "./runtime/artifacts"
    retention_days: int = Field(default=30, gt=0)

    @field_validator("root")
    @classmethod
    def expand_root(cls, value: str) -> str:
        return _expand_path(value)


class ScheduleSettings(StrictModel):
    enabled: bool = False
    interval_seconds: int = Field(default=300, gt=0)


class PromptSettings(StrictModel):
    overrides: dict[str, str] = Field(default_factory=dict)

    @field_validator("overrides")
    @classmethod
    def expand_override_paths(cls, value: dict[str, str]) -> dict[str, str]:
        return {key: _expand_path(path) for key, path in value.items()}


class ProjectConfig(StrictModel):
    id: ProjectId
    name: str
    repository: str
    base_branch: str = "main"
    github: GitHubSettings
    workspace_root: str
    database_path: str = "./runtime/feature-builder.sqlite3"
    legacy_repository: str | None = None
    reference_application_url: str | None = None
    codex: CodexSettings = Field(default_factory=CodexSettings)
    prompts: PromptSettings = Field(default_factory=PromptSettings)
    verification: VerificationSettings = Field(default_factory=VerificationSettings)
    retries: RetrySettings = Field(default_factory=RetrySettings)
    resources: ResourceSettings = Field(default_factory=ResourceSettings)
    schedule: ScheduleSettings = Field(default_factory=ScheduleSettings)
    artifacts: ArtifactSettings = Field(default_factory=ArtifactSettings)
    allowed_repositories: list[str] = Field(default_factory=list)

    @field_validator(
        "repository",
        "workspace_root",
        "database_path",
        "legacy_repository",
        "allowed_repositories",
        mode="before",
    )
    @classmethod
    def expand_paths(cls, value: Any) -> Any:
        if value is None:
            return None
        if isinstance(value, list):
            return [_expand_path(item) for item in value]
        if isinstance(value, str):
            return _expand_path(value)
        return value

    @field_validator("repository")
    @classmethod
    def require_repository(cls, value: str) -> str:
        if not Path(value).is_absolute():
            raise ValueError("repository must resolve to an absolute path")
        return value

    @field_validator("workspace_root")
    @classmethod
    def require_workspace_root(cls, value: str) -> str:
        if not Path(value).is_absolute():
            raise ValueError("workspace_root must resolve to an absolute path")
        return value

    def validate_repository_allowlist(self) -> None:
        if self.allowed_repositories:
            resolved_repository = Path(self.repository).resolve()
            allowed = {Path(path).resolve() for path in self.allowed_repositories}
            if resolved_repository not in allowed:
                raise ConfigurationError(
                    f"Repository {resolved_repository} is not in allowed_repositories"
                )


def load_project_config(path: str | Path) -> ProjectConfig:
    """Load one YAML project file, expanding environment and home references."""
    config_path = Path(path).expanduser().resolve()
    try:
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ConfigurationError("Project configuration must be a YAML mapping")
        project = ProjectConfig.model_validate(raw)
        project.validate_repository_allowlist()
        return project
    except (OSError, yaml.YAMLError, ValueError) as error:
        if isinstance(error, ConfigurationError):
            raise
        raise ConfigurationError(f"Invalid project configuration {config_path}: {error}") from error

