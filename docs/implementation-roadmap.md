# Implementation Roadmap

This checklist tracks the first safe, verifiable implementation of Feature
Builder. Capabilities that require a locally installed Codex CLI, authenticated
GitHub access, or human approval are explicitly not represented as complete.

## Milestone 1 — Repository foundation

- [x] Inspect repository root, tracked files, working-tree status, and available
  Codex CLI.
- [x] Create this implementation roadmap before implementation changes.
- [x] Establish Python packaging, supported runtime constraints, and source
  layout.
- [x] Add validated project configuration, domain models, state transitions,
  and engineering/security standards.
- [x] Add generic and illustrative Referee Schedule example configurations.

## Milestone 2 — Execution adapters and verification

- [x] Add safe subprocess execution and process-group timeout handling.
- [ ] Add Codex CLI capability detection, event parsing, failure classification,
  timeout, cancellation, and safe-unavailable behavior. Version/help inspection
  and conservative classification exist; task execution is disabled because
  Codex CLI is absent and its supported interface cannot be verified.
- [x] Add independent verification command runner and result capture.
- [ ] Add focused tests using fakes; tests exist but the suite is currently
  failing because of known persistence and artifact-path defects. Measured
  coverage exceeds the configured threshold, but failures remain unresolved.

## Milestone 3 — Durable workflow

- [ ] Add SQLite migrations, transactional repositories, and durable lifecycle
  state. The initial SQLite schema/repository exists, but migration setup fails
  because `schema_migrations` is created twice.
- [x] Add dependency ordering and duplicate-claim protection.
- [ ] Add bounded remediation/review retry policy and recovery records.
- [ ] Add prompt templates, response schemas, artifact handling, and redaction.
  Templates, three JSON schemas, artifact helpers, and common-secret redaction
  exist; runtime rendering, schema validation, full safe artifact lifecycle,
  and the execution-result schema remain incomplete.

## Milestone 4 — Repository and GitHub integrations

- [ ] Add isolated Git worktree operations and path validation.
- [ ] Add GitHub CLI adapter with mocked tests and reconciliation boundaries.
- [ ] Ensure external operations are idempotent where possible and never merge
  or deploy automatically.

## Milestone 5 — Scheduling and resource management

- [ ] Add sequential resource-aware scheduling, pause/resume, and graceful
  cancellation.
- [ ] Add usage-limit waiting/retry state without inventing reset times.
- [ ] Add interruption recovery and safe cleanup controls.

## Milestone 6 — Discovery, reporting, and operations

- [ ] Add generic legacy/target capability discovery workflow, requiring human
  approval before publishing or implementation.
- [ ] Add reporting, documentation, troubleshooting, and operating-system
  service guidance without activating services.
- [ ] Document assumptions, threat boundaries, and incomplete capabilities.

## Milestone 7 — Demonstration and quality

- [ ] Add a disposable, offline fake-adapter demonstration.
- [ ] Add unit/integration test coverage for implemented behaviors.
- [ ] Run lint, formatting, static typing, tests/coverage, package build,
  installation smoke test, CLI help/doctor, and configuration validation.
- [ ] Review repository contents for accidental credentials or runtime output.
- [ ] Update this checklist with completed work and remaining blockers.

## Initial constraints and decisions

- The repository was clean at the start and contained only `README.md`; no
  existing source, configuration, local environment files, or license files
  were removed.
- Python 3.12.3 is available, while the requested minimum is Python 3.13.
  Packaging will target Python 3.13+ and local execution on this host may
  therefore require a compatible interpreter.
- Codex CLI is not installed. Its supported noninteractive flags and JSONL
  behavior must not be guessed; real Codex execution remains blocked until its
  installed version/help and official behavior can be checked.
- No real GitHub resources, paid usage, remote writes, production systems, or
  persistent services will be used.
- The initial implementation is committed and pushed on
  `feature-builder/foundation`. A draft pull request was not created because
  the GitHub creation action was denied.
- Latest validation on the available Python 3.12.3 environment collected 39
  tests: 34 passed, 2 failed, and 3 errored. Four database tests fail because
  migration setup creates `schema_migrations` twice. One artifact test shows
  that a symlinked artifact filename can escape the artifact root. Total
  coverage is 84.08% against the configured 80% floor. Ruff and mypy still
  report unresolved findings in application code.
- Both example YAML files and all present JSON schemas parse/validate, and CLI
  help works under Python 3.12. Python 3.13 installation was denied by the
  environment, so requested-runtime validation and package installation smoke
  tests were not performed.
