# Implementation Roadmap

This checklist tracks the first safe, verifiable implementation of Feature
Builder. Capabilities that require a locally installed Codex CLI, authenticated
GitHub access, or human approval are explicitly not represented as complete.

## Milestone 1 — Repository foundation

- [x] Inspect repository root, tracked files, working-tree status, and available
  Codex CLI.
- [x] Create this implementation roadmap before implementation changes.
- [ ] Establish Python packaging, supported runtime constraints, and source
  layout.
- [ ] Add validated project configuration, domain models, state transitions,
  and engineering/security standards.
- [ ] Add complete generic and Referee Schedule example configurations.

## Milestone 2 — Execution adapters and verification

- [ ] Add injectable subprocess protocol and safe subprocess implementation.
- [ ] Add Codex CLI capability detection, event parsing, failure classification,
  timeout, cancellation, and safe-unavailable behavior.
- [ ] Add independent verification command runner and result capture.
- [ ] Add focused tests using fakes; no tests may require Codex credentials.

## Milestone 3 — Durable workflow

- [ ] Add SQLite migrations, transactional repositories, and durable lifecycle
  state.
- [ ] Add dependency ordering and duplicate-claim protection.
- [ ] Add bounded remediation/review retry policy and recovery records.
- [ ] Add prompt templates, response schemas, artifact handling, and redaction.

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
