import pytest

from feature_builder.orchestration.dependencies import (
    DependencyCycleError,
    eligible_features,
    topological_order,
)


def test_topological_order_places_prerequisites_first():
    order = topological_order({"api": ["model"], "model": [], "web": ["api"]})
    assert order.index("model") < order.index("api") < order.index("web")


def test_topological_order_rejects_cycles_and_missing_dependencies():
    with pytest.raises(DependencyCycleError):
        topological_order({"a": ["b"], "b": ["a"]})
    with pytest.raises(ValueError, match="Unknown prerequisite"):
        topological_order({"a": ["missing"]})


def test_eligible_only_returns_features_with_completed_prerequisites():
    assert eligible_features({"a": [], "b": ["a"], "c": ["missing"]}, {"a"}) == [
        "b"
    ]
