import pytest

from feature_builder.exceptions import InvalidTransitionError
from feature_builder.models import Feature, WorkflowState
from feature_builder.persistence.repositories import FeatureRepository


def test_migrations_and_feature_state_persist(database):
    repository = FeatureRepository(database)
    repository.register_project("demo", "Demo", "/tmp/demo")
    feature = Feature(project_id="demo", title="Independent", issue_number=12)
    repository.add(feature)
    execution_id = repository.create_execution(feature.id)
    assert repository.get(feature.id).state is WorkflowState.DISCOVERING
    repository.record_event(execution_id, "started", stage="discovery", data={"x": 1})
    assert database.execute("SELECT COUNT(*) FROM execution_events").fetchone()[0] == 1
    assert database.execute("SELECT COUNT(*) FROM schema_migrations").fetchone()[0] == 1


def test_duplicate_execution_claim_is_rejected(database):
    repository = FeatureRepository(database)
    repository.register_project("demo", "Demo", "/tmp/demo")
    feature = Feature(project_id="demo", title="Only once")
    repository.add(feature)
    repository.create_execution(feature.id)
    with pytest.raises(InvalidTransitionError):
        repository.create_execution(feature.id)


def test_dependency_gate_blocks_execution_until_complete(database):
    repository = FeatureRepository(database)
    repository.register_project("demo", "Demo", "/tmp/demo")
    prerequisite = Feature(project_id="demo", title="Prerequisite")
    repository.add(prerequisite)
    dependent = Feature(
        project_id="demo", title="Dependent", dependencies=(prerequisite.id,)
    )
    repository.add(dependent)
    assert repository.eligible("demo") == [prerequisite.id]
    with pytest.raises(InvalidTransitionError):
        repository.create_execution(dependent.id)
    repository.transition(prerequisite.id, WorkflowState.DISCOVERING)
    repository.transition(prerequisite.id, WorkflowState.PLANNING)
    repository.transition(prerequisite.id, WorkflowState.IMPLEMENTING)
    repository.transition(prerequisite.id, WorkflowState.VERIFYING)
    repository.transition(prerequisite.id, WorkflowState.REVIEWING)
    repository.transition(prerequisite.id, WorkflowState.ACCEPTANCE_TESTING)
    repository.transition(prerequisite.id, WorkflowState.PREPARING_PULL_REQUEST)
    repository.transition(prerequisite.id, WorkflowState.READY_FOR_REVIEW)
    repository.transition(prerequisite.id, WorkflowState.COMPLETED)
    assert repository.eligible("demo") == [dependent.id]

