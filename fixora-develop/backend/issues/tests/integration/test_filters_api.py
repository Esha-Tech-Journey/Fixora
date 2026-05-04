"""
Integration-style tests for issue filter API behaviour.

These tests exercise the view + serializer wiring with mocked service and
serialization dependencies, keeping them fast and deterministic.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, force_authenticate

from issues.models import Issue
from issues.views import IssueListCreateView


@pytest.fixture
def api_factory() -> APIRequestFactory:
    """Return an API request factory."""
    return APIRequestFactory()


@pytest.fixture
def auth_user() -> SimpleNamespace:
    """Return a lightweight authenticated user object."""
    return SimpleNamespace(id=21, pk=21, is_authenticated=True)


class TestIssueFilterAPI:
    """Test issue list endpoint filter handling."""

    def test_get_applies_valid_combined_filters(self, api_factory, auth_user):
        mock_service = Mock()
        mock_paginator = Mock()
        mock_service.list_issues.return_value = ["issue-1", "issue-2"]
        mock_paginator.paginate_queryset.return_value = None

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.StandardPagination", return_value=mock_paginator
        ), patch("issues.views.IssueReadSerializer") as serializer_cls:
            serializer_cls.return_value.data = [{"id": 1}, {"id": 2}]

            request = api_factory.get(
                "/api/issues/",
                {
                    "status": Issue.Status.TO_DO,
                    "priority": Issue.Priority.HIGH,
                    "assignee": 7,
                    "q": "login",
                },
            )
            force_authenticate(request, user=auth_user)

            response = IssueListCreateView.as_view()(request)

        assert response.status_code == 200
        assert response.data == [{"id": 1}, {"id": 2}]
        mock_service.list_issues.assert_called_once_with(
            status=Issue.Status.TO_DO,
            priority=Issue.Priority.HIGH,
            assignee=7,
            q="login",
        )

    def test_get_returns_400_for_invalid_filter_params(self, api_factory, auth_user):
        mock_service = Mock()
        mock_paginator = Mock()

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.StandardPagination", return_value=mock_paginator
        ):
            request = api_factory.get("/api/issues/", {"status": "INVALID"})
            force_authenticate(request, user=auth_user)

            response = IssueListCreateView.as_view()(request)

        assert response.status_code == 400
        mock_service.list_issues.assert_not_called()

    def test_get_returns_empty_list_when_filters_match_nothing(self, api_factory, auth_user):
        mock_service = Mock()
        mock_paginator = Mock()
        mock_service.list_issues.return_value = []
        mock_paginator.paginate_queryset.return_value = None

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.StandardPagination", return_value=mock_paginator
        ), patch("issues.views.IssueReadSerializer") as serializer_cls:
            serializer_cls.return_value.data = []

            request = api_factory.get("/api/issues/", {"q": "does-not-exist"})
            force_authenticate(request, user=auth_user)

            response = IssueListCreateView.as_view()(request)

        assert response.status_code == 200
        assert response.data == []
        mock_service.list_issues.assert_called_once_with(q="does-not-exist")

    def test_get_returns_paginated_response_when_paginator_has_page(self, api_factory, auth_user):
        mock_service = Mock()
        mock_paginator = Mock()
        mock_service.list_issues.return_value = ["issue-1", "issue-2", "issue-3"]
        mock_paginator.paginate_queryset.return_value = ["issue-1", "issue-2"]
        mock_paginator.get_paginated_response.return_value = Response(
            {"count": 3, "results": [{"id": 1}, {"id": 2}]}
        )

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.StandardPagination", return_value=mock_paginator
        ), patch("issues.views.IssueReadSerializer") as serializer_cls:
            serializer_cls.return_value.data = [{"id": 1}, {"id": 2}]

            request = api_factory.get("/api/issues/", {"page": 1, "page_size": 2})
            force_authenticate(request, user=auth_user)

            response = IssueListCreateView.as_view()(request)

        assert response.status_code == 200
        assert response.data == {"count": 3, "results": [{"id": 1}, {"id": 2}]}
        mock_paginator.paginate_queryset.assert_called_once()
        mock_paginator.get_paginated_response.assert_called_once_with([{"id": 1}, {"id": 2}])
