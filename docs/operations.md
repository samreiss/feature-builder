# Operations

The current commands are read-only diagnostics/configuration validation plus
SQLite status reporting. No continuous service or autonomous issue runner is
implemented. Do not configure launchd/systemd to run this prototype.

The intended operational model is a single sequential worker with durable
SQLite state and isolated feature worktrees. Before enabling one in a future
release, operators must define an OS account, repository allowlist, trusted
verification commands, disk limits, artifact retention, notification/approval
policy, and recovery procedure.

## Future service setup

No launchd plist or systemd unit is activated or installed automatically.
When the scheduler is implemented, run it under a dedicated low-privilege
account, use absolute paths and a restricted environment, and verify graceful
shutdown/restart behavior before enabling persistent operation.
