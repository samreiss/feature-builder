import pytest

from feature_builder.exceptions import InvalidTransitionError
from feature_builder.models import Feature, WorkflowState, transition_allowed


def test_feature_transition_returns_new_immutable_model():
    feature = Feature(project_id="demo", title="Example")
    implementing = feature.transition(WorkflowState.DISCOVERING)
    assert feature.state is WorkflowState.QUEUED
    assert implementing.state is WorkflowState.DISCOVERING


def test_terminal_state_cannot_restart_without_explicit_requeue():
    feature = Feature(project_id="demo", title="Example", state=WorkflowState.COMPLETED)
    with pytest.raises(InvalidTransitionError):
        feature.transition(WorkflowState.QUEUED)


def test_transition_matrix_has_terminal_completion():
    assert not transition_allowed(WorkflowState.COMPLETED, WorkflowState.QUEUED)
    assert transition_allowed(WorkflowState.READY_FOR_REVIEW, WorkflowState.COMPLETED)
