"""Dependency validation and deterministic feature ordering."""

from __future__ import annotations

from collections import defaultdict, deque
from collections.abc import Iterable

from feature_builder.exceptions import FeatureBuilderError


class DependencyCycleError(FeatureBuilderError):
    """Raised when feature dependencies contain a cycle."""


def topological_order(
    dependencies: dict[str, Iterable[str]],
) -> list[str]:
    """Return prerequisite-first ordering, rejecting missing references/cycles."""
    nodes = set(dependencies)
    indegree = {node: 0 for node in nodes}
    dependents: dict[str, set[str]] = defaultdict(set)
    for node, prerequisites in dependencies.items():
        for prerequisite in prerequisites:
            if prerequisite not in nodes:
                raise ValueError(f"Unknown prerequisite {prerequisite!r} for {node!r}")
            indegree[node] += 1
            dependents[prerequisite].add(node)
    ready = deque(sorted(node for node, degree in indegree.items() if degree == 0))
    result: list[str] = []
    while ready:
        node = ready.popleft()
        result.append(node)
        for dependent in sorted(dependents[node]):
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                ready.append(dependent)
    if len(result) != len(nodes):
        cyclic = sorted(node for node, degree in indegree.items() if degree)
        raise DependencyCycleError(f"Feature dependency cycle: {', '.join(cyclic)}")
    return result


def eligible_features(
    dependencies: dict[str, Iterable[str]], completed: set[str]
) -> list[str]:
    """Return unfinished features whose prerequisites are all completed."""
    return sorted(
        feature
        for feature, prerequisites in dependencies.items()
        if feature not in completed and set(prerequisites) <= completed
    )

