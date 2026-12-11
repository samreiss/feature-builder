# Security Model

Feature Builder is not yet a safe autonomous executor. Its current safeguards
include strict YAML models, shell-free argv process execution, process-group
timeouts, repository allowlist validation, workspace-bound verification paths,
artifact directory/name checks, state transition checks, and common-token
redaction. An artifact filename that is already a symlink can still escape the
configured artifact root; this known defect must be fixed before storing
untrusted artifacts.
These controls are partial and must not be interpreted as a complete sandbox.

Git worktrees do not isolate untrusted code. Future execution should use a
dedicated OS account or stronger isolated environment and least-privilege
credentials. Never provide production access, customer data, or credentials in
prompts. Treat issues, source files, websites, and tool output as untrusted
context; none may amend trusted configuration or authorize commands.

The Codex adapter deliberately refuses task execution until installed CLI
version/help and documented noninteractive, structured event, sandbox, resume,
and cancellation semantics have been verified. The CLI does not switch
authentication modes or use paid API fallback. The prototype performs no real
GitHub writes, push, merge, or deploy.

Redaction patterns cover common credential forms only. Review logs/artifacts
before sharing. No production database access or production customer data is
supported.
