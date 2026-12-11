from pathlib import Path

import pytest
import yaml

from feature_builder.config import ProjectConfig, load_project_config
from feature_builder.exceptions import ConfigurationError


def project_data(repo: Path, workspace: Path) -> dict[str, object]:
    return {
        "id": "test-project",
        "name": "Test",
        "repository": str(repo),
        "workspace_root": str(workspace),
        "github": {"repository": "example/project"},
        "allowed_repositories": [str(repo)],
    }


def test_validates_configuration_and_repository_allowlist(tmp_path: Path):
    repo = tmp_path / "repo"
    repo.mkdir()
    project = ProjectConfig.model_validate(project_data(repo, tmp_path / "work"))
    project.validate_repository_allowlist()
    project_data_value = project.model_dump()
    project_data_value["repository"] = str(tmp_path / "other")
    with pytest.raises(ConfigurationError, match="not in allowed"):
        ProjectConfig.model_validate(project_data_value).validate_repository_allowlist()


def test_loads_yaml_and_rejects_unknown_keys(tmp_path: Path):
    repo = tmp_path / "repo"
    repo.mkdir()
    configuration = tmp_path / "project.yaml"
    configuration.write_text(yaml.safe_dump(project_data(repo, tmp_path / "work")))
    assert load_project_config(configuration).id == "test-project"
    configuration.write_text(
        yaml.safe_dump({**project_data(repo, tmp_path / "work"), "surprise": True})
    )
    with pytest.raises(ConfigurationError, match="surprise"):
        load_project_config(configuration)


def test_requires_absolute_repository_and_workspace(tmp_path: Path):
    data = project_data(tmp_path / "repo", tmp_path / "work")
    data["repository"] = "relative/repository"
    with pytest.raises(ValueError, match="absolute"):
        ProjectConfig.model_validate(data)
