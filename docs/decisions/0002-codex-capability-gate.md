# ADR 0002: Refuse Unverified Codex CLI Execution

**Status:** accepted

## Context

Codex CLI was absent when the adapter was designed. Its exact supported
noninteractive and structured event interface could not be inspected locally.

## Decision

Provide version/help inspection and an explicit unavailable error for task
execution. Do not guess flags or disable sandbox/approval controls.

## Consequences

The prototype cannot autonomously implement work. This is safer than silently
using an unsupported interface. Revisit only after official documentation and
the installed version are inspected and tested with mocked/isolated execution.
