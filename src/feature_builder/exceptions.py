"""Application-specific exceptions."""


class FeatureBuilderError(Exception):
    """Base exception for expected application failures."""


class ConfigurationError(FeatureBuilderError):
    """Raised when project configuration is invalid."""


class InvalidTransitionError(FeatureBuilderError):
    """Raised when a lifecycle transition is not permitted."""


class AdapterUnavailableError(FeatureBuilderError):
    """Raised when a required external adapter capability is unavailable."""


class ProcessExecutionError(FeatureBuilderError):
    """Raised when a subprocess cannot be executed safely."""

