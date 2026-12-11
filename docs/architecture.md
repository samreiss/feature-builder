# Architecture

The package uses a dependency direction from the CLI into configuration and
workflow services; services depend on typed adapters, not CLI output formats.
SQLite is the durable local execution store. The verification runner executes
trusted configured argv commands independently from Codex.

The current implementation provides models, a state-transition map, dependency
ordering, SQLite schema/repository primitives, sequential resource locks,
subprocess execution, verification result capture, logging/redaction, and a
small CLI. It does not yet compose them into the full autonomous feature
lifecycle.

```mermaid
flowchart TD
  User --> CLI
  CLI --> YAML[Pydantic configuration]
  CLI --> Service[Orchestration services]
  Service --> SQLite[(SQLite)]
  Service --> Runner[Verification runner]
  Service --> Adapters[Typed external adapters]
  Adapters --> Codex[Codex CLI]
  Adapters --> Git[Git/worktrees]
  Adapters --> GH[GitHub CLI]
```

Prompt templates and schemas live at repository top-level and are included in
the wheel under the package namespace by the build configuration. Verify
resource lookup through `importlib.resources` when expanding runtime prompt
rendering.
