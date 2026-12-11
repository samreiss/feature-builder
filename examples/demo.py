"""Offline feature-builder workflow primitives demonstration."""

from feature_builder.models import Feature, WorkflowState
from feature_builder.orchestration.dependencies import eligible_features
from feature_builder.persistence.database import connect_database
from feature_builder.persistence.repositories import FeatureRepository


def main() -> None:
    connection = connect_database(":memory:")
    repository = FeatureRepository(connection)
    repository.register_project("demo", "Disposable offline demo", "/tmp/demo")
    feature = Feature(project_id="demo", title="Demonstration feature")
    repository.add(feature)
    print(f"Eligible before claim: {repository.eligible('demo')}")
    execution = repository.create_execution(feature.id)
    repository.record_event(execution, "demo_started", stage="planning")
    dependencies = {"demo-feature": []}
    print(f"Dependency-ready: {eligible_features(dependencies, set())}")
    print(f"Persisted state: {repository.get(feature.id).state}")
    print("No Codex, GitHub, network, or project repository was used.")
    connection.close()


if __name__ == "__main__":
    main()
