# Troubleshooting

- **Unsupported Python:** use Python 3.13 or newer; the current runtime here
  does not support 3.12.
- **Invalid YAML:** run `feature-builder validate --project FILE`; unknown keys
  are rejected, and required paths must be absolute after expansion.
- **Repository allowlist error:** add the exact resolved target path to the
  local `allowed_repositories` configuration.
- **Codex CLI unavailable:** `codex-doctor` only inspects an installed CLI;
  task execution remains disabled until its behavior is verified.
- **Database permission/locking issues:** place SQLite under a user-owned local
  directory, not a network filesystem; SQLite uses WAL and a busy timeout.
- **Verification timeout:** increase the trusted command's timeout or
  investigate the command itself. A timeout is a failed check, not success.

The current CLI does not yet provide automatic recovery or a full execution
diagnostic bundle. Preserve the SQLite database and artifact directory when
reporting issues.
