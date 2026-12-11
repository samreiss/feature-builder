# Codex CLI Integration

The installed Codex CLI was not available during the initial implementation.
No execution flags are assumed. `codex-doctor --project FILE` runs only
`codex --version` and `codex --help`. The current `CodexAdapter.execute` raises
an explicit unavailable-capability error rather than invoking a guessed
interface.

Before enabling task execution, verify official current documentation and the
installed binary's exact behavior for noninteractive execution, JSONL events,
session identifiers/resume, sandbox selection, cancellation, exit codes, usage
limits, and authentication failures. Use workspace-write for implementation,
read-only for review, and do not disable sandboxing or bypass approvals.

Use the existing CLI's authenticated subscription session only. Never
configure a separately billed API fallback or purchase usage automatically.
