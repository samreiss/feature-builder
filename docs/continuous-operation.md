# Continuous Operation Guidance

Feature Builder currently has no supported continuous runner. Do not create or
activate launchd/systemd services for this prototype. When an execution service
is implemented, service configuration must run under a dedicated low-privilege
account, use absolute working/configuration paths, avoid secrets in command
lines/logs, restart only after reconciliation, and support graceful stop.

The eventual launchd/systemd unit should be written and reviewed as a separate
deployment artifact; no service is installed by `make install` or CI.
