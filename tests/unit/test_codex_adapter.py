from pathlib import Path

import pytest

from feature_builder.adapters import codex
from feature_builder.adapters.codex import CodexAdapter, CodexFailure
from feature_builder.adapters.subprocess import ProcessResult
from feature_builder.exceptions import AdapterUnavailableError


def result(command: list[str], output: str, exit_code: int = 0) -> ProcessResult:
    return ProcessResult(
        command=tuple(command),
        started_at=1.0,
        ended_at=2.0,
        exit_code=exit_code,
        stdout=output,
        stderr="",
    )


def test_codex_inspection_records_version_and_help(monkeypatch, tmp_path: Path):
    def fake_run(command: list[str], **kwargs: object) -> ProcessResult:
        del kwargs
        if command[-1] == "--version":
            return result(command, "codex 1.2")
        return result(command, "Codex help")

    monkeypatch.setattr(codex, "run_process", fake_run)
    adapter = CodexAdapter("/fake/codex")
    assert adapter.inspect(tmp_path) == ("codex 1.2", "Codex help")
    assert adapter.version_output == "codex 1.2"


def test_codex_inspection_failure_and_execution_are_safe(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(
        codex,
        "run_process",
        lambda command, **kwargs: result(command, "", 1),
    )
    with pytest.raises(AdapterUnavailableError, match="inspect"):
        CodexAdapter("/fake/codex").inspect(tmp_path)
    with pytest.raises(AdapterUnavailableError, match="disabled"):
        CodexAdapter().execute()


@pytest.mark.parametrize(
    ("message", "failure"),
    [
        ("quota exceeded", CodexFailure.USAGE_LIMIT),
        ("permission denied", CodexFailure.PERMISSION),
        ("service unavailable", CodexFailure.TEMPORARY_SERVICE),
        ("unexpected", CodexFailure.UNKNOWN),
    ],
)
def test_codex_failure_classification(message: str, failure: CodexFailure):
    assert CodexFailure(failure) is codex.classify_codex_failure(1, message)
