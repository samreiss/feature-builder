# ADR 0001: Local SQLite and Sequential Worker

**Status:** accepted for the initial implementation

## Context

The first execution environment is an existing Mac. The platform must remain
standalone and operate without a mandatory server or external database, while
keeping recoverable state across restarts.

## Decision

Use SQLite with foreign-key enforcement, WAL, busy timeout, and versioned schema
migrations. Default scheduling configuration to one concurrent feature and
provide an in-process exclusive resource-lock primitive.

## Consequences

This keeps deployment simple and local. SQLite is not intended for shared
network filesystems, and process-local resource locks do not coordinate
multiple independent workers; distributed/lease coordination remains future
work.
