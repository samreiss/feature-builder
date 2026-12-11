# GitHub Integration

GitHub CLI is the intended adapter, but issue discovery, label updates,
comments, reconciliation, CI status, and pull request creation are not yet
implemented in the application. No real GitHub write operation is enabled.

Future behavior must process only explicitly approved issues, treat issue
content as untrusted, use configured labels, prevent duplicate executions/PRs,
reconcile interrupted operations before retry, and leave merging, deployment,
and issue closure to explicit human approval. Normal tests must use mocks.
