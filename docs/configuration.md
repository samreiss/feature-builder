# Project Configuration

Each project is an independent YAML file validated by strict Pydantic models.
Unknown keys are errors. Paths expand home and environment variables and the
target repository/workspace must be absolute after expansion.

Start from `projects/example.yaml`. Set a real local target path, exact
`owner/repository` GitHub identifier, workspace root, and explicit repository
allowlist. Never put credentials in the file. `verification.commands` is
trusted local executable policy: each command is an argv list, with a working
directory, timeout, and required/optional flag.

The Referee Schedule file is a template, not validated evidence of a real
repository or build target. Edit paths, profiles, test commands, mobile schemes,
and integration environment setup only after verifying them locally.

Current limitations: project schedules and resource settings are parsed but
not yet connected to a continuously running execution engine; prompt override
files are parsed but not rendered by the CLI.
