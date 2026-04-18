class PipelineError(RuntimeError):
    """Base exception for pipeline failures."""


class DataFetchError(PipelineError):
    """Raised when a source fetch fails."""


class DataValidationError(PipelineError):
    """Raised when validation checks fail."""


class StorageError(PipelineError):
    """Raised when storage or persistence fails."""

