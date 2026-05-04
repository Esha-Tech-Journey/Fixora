"""
common/exceptions.py

Defines application-level exception classes and the custom DRF exception
handler for the Fixora Issue Tracker.

ApplicationError is the base for all domain exceptions. Subclasses carry
a meaningful default HTTP status code and message so call sites can raise
them with minimal boilerplate.  The custom_exception_handler integrates
these exceptions with DRF's response pipeline and ensures they are logged
consistently.
"""

import logging
from typing import Any, Optional

from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Base Exception
# ---------------------------------------------------------------------------


class ApplicationError(Exception):
    """
    Base exception for all domain-level errors in Fixora Issue Tracker.

    Attributes:
        detail (str): Human-readable error message returned to the client.
        status_code (int): HTTP status code associated with this error.
    """

    def __init__(self, detail: str = "An unexpected error occurred.", status_code: int = 400) -> None:
        self.detail: str = detail
        self.status_code: int = status_code
        super().__init__(detail)


# ---------------------------------------------------------------------------
# Specific Exception Classes
# ---------------------------------------------------------------------------


class NotFoundError(ApplicationError):
    """
    Raised when a requested resource cannot be found.

    Maps to HTTP 404 Not Found.
    """

    def __init__(self, detail: str = "Resource not found.", status_code: int = 404) -> None:
        super().__init__(detail=detail, status_code=status_code)


class ValidationError(ApplicationError):
    """
    Raised when incoming data fails business-rule validation.

    Maps to HTTP 400 Bad Request.
    """

    def __init__(self, detail: str = "Validation error.", status_code: int = 400) -> None:
        super().__init__(detail=detail, status_code=status_code)


class AuthenticationError(ApplicationError):
    """
    Raised when a user cannot be authenticated.

    Maps to HTTP 401 Unauthorized.
    """

    def __init__(self, detail: str = "Authentication failed.", status_code: int = 401) -> None:
        super().__init__(detail=detail, status_code=status_code)


class PermissionDeniedError(ApplicationError):
    """
    Raised when an authenticated user lacks the required permissions.

    Maps to HTTP 403 Forbidden.
    """

    def __init__(self, detail: str = "Permission denied.", status_code: int = 403) -> None:
        super().__init__(detail=detail, status_code=status_code)


# ---------------------------------------------------------------------------
# DRF Exception Handler
# ---------------------------------------------------------------------------


def custom_exception_handler(exc: Exception, context: Any) -> Optional[Response]:
    """
    Custom DRF exception handler for Fixora Issue Tracker.

    Behaviour:
    - If ``exc`` is an :class:`ApplicationError` subclass, log it at WARNING
      level and return a JSON response of the form ``{"error": "<detail>"}``.
    - Otherwise, delegate to DRF's built-in ``exception_handler``. If that
      produces a response, the HTTP status code is injected into
      ``response.data`` under the key ``"status_code"`` so clients always
      receive a consistent envelope.

    Args:
        exc (Exception): The exception raised inside the view.
        context (Any): DRF context dict containing the view and request.

    Returns:
        Optional[Response]: A DRF Response if the exception is handled,
        or ``None`` to let Django's default 500 handling take over.
    """
    if isinstance(exc, ApplicationError):
        logger.warning(
            "ApplicationError: %s (status=%s)",
            exc.detail,
            exc.status_code,
        )
        return Response({"error": exc.detail}, status=exc.status_code)

    # Fall back to DRF's default handler for framework-level exceptions
    # (e.g. AuthenticationFailed, PermissionDenied, NotFound from DRF itself)
    response = exception_handler(exc, context)

    if response is not None:
        response.data["status_code"] = response.status_code

    return response
