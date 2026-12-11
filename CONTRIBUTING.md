# Contributing

Use Python 3.13+, create a virtual environment, then install development tools:

```sh
make bootstrap
```

Before submitting changes, run `make check` and the focused test suite. Tests
must mock Codex and GitHub by default; live integrations require explicit
opt-in and disposable resources. Keep configuration and verification policy
trusted and outside feature-generated changes. Update user-facing docs and the
implementation roadmap when capabilities or limitations change.

Never commit credentials, runtime state, generated logs, execution worktrees,
or production data. See `AGENTS.md` and `docs/security.md` for repository-wide
engineering and security requirements.
