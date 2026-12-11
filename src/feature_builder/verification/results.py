"""Verification result models."""

from dataclasses import dataclass

from feature_builder.adapters.subprocess import ProcessResult


@dataclass(frozen=True)
class VerificationResult:
    name: str
    command: tuple[str, ...]
    exit_code: int
    stdout: str
    stderr: str
    started_at: float
    ended_at: float
    required: bool
    timed_out: bool

    @property
    def passed(self) -> bool:
        return self.exit_code == 0 and not self.timed_out

    @classmethod
    def from_process(
        cls, name: str, result: ProcessResult, required: bool
    ) -> "VerificationResult":
        return cls(
            name=name,
            command=result.command,
            exit_code=result.exit_code,
            stdout=result.stdout,
            stderr=result.stderr,
            started_at=result.started_at,
            ended_at=result.ended_at,
            required=required,
            timed_out=result.timed_out,
        )

