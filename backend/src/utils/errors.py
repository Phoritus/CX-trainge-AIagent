from __future__ import annotations


class CXTriageError(Exception):
    """Base exception for CX triage workflow errors."""


class ExternalServiceError(CXTriageError):
    """Raised when integration calls to external systems fail."""


def format_exception(error: Exception) -> dict[str, str]:
    return {
        "error_type": error.__class__.__name__,
        "message": str(error),
    }
