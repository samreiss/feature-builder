# Resource Management

Project configuration defaults to one concurrent feature. Resource group locks
are implemented in-process, and disk requirements can be configured for
verification commands. There is not yet a scheduler coordinating Java builds,
containers, browsers, and mobile simulators across processes.

The eventual dedicated Mac mini design should preserve sequential execution,
use exclusive resource groups, measure disk availability, and clean up only
resources owned by its execution. Do not terminate unrelated processes or
assume a GPU is available/needed.
