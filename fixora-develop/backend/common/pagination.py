"""
common/pagination.py

Defines the default pagination class used across the Fixora Issue Tracker API.

StandardPagination is configured as DEFAULT_PAGINATION_CLASS in base settings.
All list endpoints inherit 20-items-per-page behaviour unless explicitly
overridden in a specific view, up to a hard ceiling of 100 items per page.
"""

from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """
    Default paginator for the Fixora Issue Tracker API.

    Clients may request a custom page size via the ``?page_size=N`` query
    parameter. The minimum is 1 and the maximum is capped at 100 to prevent
    unbounded queries.

    Example requests:
        GET /api/issues/               → 20 results (default)
        GET /api/issues/?page_size=50  → 50 results
        GET /api/issues/?page=2        → second page of results
    """

    # Default number of items returned per page
    page_size: int = 20

    # Query parameter that lets clients override the page size
    page_size_query_param: str = "page_size"

    # Absolute upper limit on items a client may request in one page
    max_page_size: int = 100
