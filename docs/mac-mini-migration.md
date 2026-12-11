# Migrating to a Dedicated Mac mini

This is operational guidance only; Feature Builder does not provision a Mac or
install services. Create a dedicated, non-admin macOS account and install a
verified Python 3.13 runtime, Git, and only the explicitly required CLIs.
Transfer project YAML after replacing local paths; never copy credentials in
configuration or source control. Authenticate approved CLIs interactively under
the dedicated account and confirm least privilege.

Back up SQLite only after cleanly stopping a future worker, and separately
decide which worktrees/artifacts are valuable. Restore to user-owned local disk,
validate configurations, inspect recovery state, and run offline tests before
enabling automation. Do not enable continuous service until pause, graceful
shutdown, recovery, isolation, and human-approval behavior are implemented.
