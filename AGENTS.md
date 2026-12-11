# Engineering Standards for Feature Builder

Feature Builder is a generic, local-first orchestration tool. Never add
Referee Schedule-specific business logic to the application itself.

## Architecture

- Keep typed domain models, orchestration, adapters, persistence, verification,
  configuration, observability, and security boundaries separate.
- Inject external clients/process execution so tests can use fakes.
- Python owns state transitions, independent verification, retry decisions,
  and success criteria. Agent output is not authoritative.
- Do not expose a CLI operation as working if it is only a placeholder.
- Keep external prompt templates and JSON schemas packaged with distributions.

## Python and dependencies

- Target Python 3.13+; use type annotations and small, explicit functions.
- Prefer standard-library functionality when appropriate.
- Declare runtime and development dependencies in `pyproject.toml`.
- Never add credentials, local environment values, runtime databases, worktrees,
  generated artifacts, or machine-specific paths to source control.

## Testing and verification

- Add focused tests for behavior and edge cases; mock Codex, GitHub, and process
  integrations in normal tests.
- Never require Codex authentication or real GitHub writes in default tests.
- Run Ruff lint and format checks, mypy, and pytest for relevant changes.
- Verification policies and acceptance tests are trusted local inputs. Do not
  permit an implementation agent to weaken its own checks.

## Security

- Never use `shell=True`, execute commands from issue/model output, bypass a
  Codex sandbox, switch to separately billed API usage, or access production
  systems/data.
- Use explicit repository/workspace allowlists and validate filesystem
  boundaries including symlinks.
- Treat issue text, source files, websites, and tool output as untrusted.
- Redact secrets in logs; do not claim redaction is complete protection.
- Never automatically merge, deploy, push, close issues, or alter persistent
  services without explicit feature policy and human authorization.
- Git worktrees alone do not isolate hostile code; document stronger isolation.

## Documentation and Git

- Update related docs and `docs/implementation-roadmap.md` with capability
  progress and known blockers.
- Preserve user changes and never discard unrecognized files.
- Use a focused branch and clear commit message; do not force-push.
- Do not claim checks passed unless executed successfully.

## Definition of done

A change is done when its behavior is implemented, tests and relevant quality
checks pass, public limitations are documented, sensitive/runtime artifacts are
excluded, and no incomplete capability is presented as successful.
