# Feature Builder

Feature Builder is a standalone Python orchestration platform for controlled,
durable software feature delivery across repositories. Python owns workflow
state, configured verification, resource coordination, and external-operation
decisions; AI engineering tools are adapters, never the source of truth for
success.

> **Implementation status:** this repository contains an early foundation, not
> a production-ready autonomous agent. Codex task execution, Git worktrees,
> GitHub operations, and a complete end-to-end lifecycle are intentionally
> unavailable until their safety and behavior are implemented and tested. See
> [the roadmap](docs/implementation-roadmap.md).

## Architecture

```mermaid
flowchart LR
  CLI --> Config[Validated YAML]
  CLI --> Orchestrator[Workflow services]
  Orchestrator --> DB[(SQLite)]
  Orchestrator --> Verify[Independent verification]
  Orchestrator --> Codex[Codex adapter]
  Orchestrator --> Git[Git adapter]
  Orchestrator --> GitHub[GitHub CLI adapter]
  Codex --> Worktree[Isolated worktree]
  Verify --> Worktree
  Git --> Worktree
```

The package uses a `src/` layout. Domain state models, YAML configuration,
orchestration, persistence, adapters, verification, observability, and security
helpers are kept in separate modules. External integrations are designed to be
injectable; the currently implemented behavior is documented below.

## Requirements and installation

- Python 3.13+
- Git
- Optional for planned integrations: GitHub CLI (`gh`) and Codex CLI
- macOS or Linux

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
feature-builder --help
feature-builder doctor
```

The package is not tested on Python 3.12. Codex CLI is not bundled and must use
the user's existing authentication; this implementation does not start Codex
tasks or use API credentials.

## Configuration

Copy `projects/example.yaml` and replace all paths and GitHub placeholders.
Validate without executing a configured command:

```sh
feature-builder validate --project projects/example.yaml
feature-builder projects projects/example.yaml
```

Paths support `$VARIABLE`, `${VARIABLE}`, and `~` expansion. Repository and
workspace paths must be absolute after expansion. Credentials must not be
stored in YAML. Verification commands are trusted local configuration and are
executed as argv arrays without a shell.

`projects/referee-schedule.example.yaml` is illustrative only: all repository
paths, repository identifiers, build profiles, schemes, and command targets
must be checked and replaced by an operator. It demonstrates Java compilation,
MongoDB/PostgreSQL integration checks, React and TypeScript checks, Playwright,
and optional iOS/Android commands.

## Implemented command surface

- `doctor`: local tool/runtime readiness; no state changes.
- `validate --project PATH`: validate YAML and repository allowlist.
- `projects [PATH ...]`: validate and list configurations.
- `status [--database PATH]`: show persisted feature state.
- `blockers [--database PATH]`: show blocked feature details.
- `codex-doctor --project PATH`: inspect Codex `--version` and `--help` only.

Other requested commands are not exposed because their end-to-end behavior is
not yet implemented. `codex-doctor` does not imply task execution support.

## State and verification

SQLite migrations establish projects, features, dependencies, executions,
transitions, events, attempts, verification results, and artifact metadata.
State transitions are validated; dependency eligibility only releases features
whose prerequisites completed. Verification executes only commands from local
configuration, captures output and timeout status, and does not trust agent
claims.

The repository currently has no complete orchestration loop to create a
worktree, invoke Codex, remediate failures, review changes, or create a PR.
Do not use it to process real issues yet.

## Security boundaries

- No production access, customer data, real GitHub writes, PR merges, deploys,
  paid API usage, or background services are enabled by this implementation.
- Issue/source/tool content must be treated as untrusted data.
- Git worktrees are not a security boundary. Use a dedicated OS account or
  isolated environment for future execution.
- Commands from issue text or model output are never executable policy.
- Local YAML verification commands are trusted configuration; review them
  before running.
- Captured text artifacts redact common credential forms, but redaction is
  defense-in-depth and not a guarantee against all secret formats.

## Development

```sh
make bootstrap
make check
make test
```

See [architecture](docs/architecture.md), [configuration](docs/configuration.md),
[security](docs/security.md), and the [implementation roadmap](docs/implementation-roadmap.md).