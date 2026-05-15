class DataOrchestrationError(Exception):
    """Base error for data pipeline orchestration."""


class ProviderNotFoundError(DataOrchestrationError):
    """Raised when no registered provider can serve the request."""
