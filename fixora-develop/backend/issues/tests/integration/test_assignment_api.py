"""
Integration-style tests for assignment-related issue API behaviour.

There is no separate assignment endpoint in the current API, so assignment is
verified through the normal issue update flow.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from rest_framework.test import APIRequestFactory, force_authenticate

from common.exceptions import PermissionDeniedError, ValidationError
from issues.views import IssueDetailView


@pytest.fixture
def api_factory() -> APIRequestFactory:
    """Return an API request factory."""
    return APIRequestFactory()


@pytest.fixture
def auth_user() -> SimpleNamespace:
    """Return a lightweight authenticated user object."""
    return SimpleNamespace(id=21, pk=21, is_authenticated=True)


class TestIssueAssignmentAPI:
    """Test assignment behaviour through the issue update endpoint."""

    def test_patch_can_assign_issue_successfully(self, api_factory, auth_user):
        mock_service = Mock()
        updated_issue = SimpleNamespace(id=10, title="Broken login")
        mock_service.update_issue.return_value = updated_issue

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.IssueWriteSerializer"
        ) as write_serializer_cls, patch("issues.views.IssueReadSerializer") as read_serializer_cls:
            assignee = SimpleNamespace(id=8, pk=8, is_active=True)
            serializer = Mock()
            serializer.validated_data = {"assignee": assignee}
            serializer.is_valid.return_value = True
            write_serializer_cls.return_value = serializer
            read_serializer_cls.return_value.data = {"id": 10, "assignee": {"id": 8}}

            request = api_factory.patch("/api/issues/10/", {"assignee": 8}, format="json")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=10)

        assert response.status_code == 200
        mock_service.enforce_update_permission.assert_called_once_with(
            issue_id=10,
            actor_user_id=auth_user.id,
            data={"assignee": assignee},
        )
        mock_service.update_issue.assert_called_once_with(issue_id=10, data={"assignee": assignee})
        assert response.data == {"id": 10, "assignee": {"id": 8}}

    def test_patch_can_unassign_issue_successfully(self, api_factory, auth_user):
        mock_service = Mock()
        updated_issue = SimpleNamespace(id=10, title="Broken login")
        mock_service.update_issue.return_value = updated_issue

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.IssueWriteSerializer"
        ) as write_serializer_cls, patch("issues.views.IssueReadSerializer") as read_serializer_cls:
            serializer = Mock()
            serializer.validated_data = {"assignee": None}
            serializer.is_valid.return_value = True
            write_serializer_cls.return_value = serializer
            read_serializer_cls.return_value.data = {"id": 10, "assignee": None}

            request = api_factory.patch("/api/issues/10/", {"assignee": None}, format="json")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=10)

        assert response.status_code == 200
        mock_service.update_issue.assert_called_once_with(issue_id=10, data={"assignee": None})
        assert response.data == {"id": 10, "assignee": None}

    def test_patch_assignment_returns_403_when_permission_denied(self, api_factory, auth_user):
        mock_service = Mock()
        mock_service.enforce_update_permission.side_effect = PermissionDeniedError("Forbidden")

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.IssueWriteSerializer"
        ) as write_serializer_cls:
            serializer = Mock()
            serializer.validated_data = {"assignee": SimpleNamespace(id=8, pk=8)}
            serializer.is_valid.return_value = True
            write_serializer_cls.return_value = serializer

            request = api_factory.patch("/api/issues/10/", {"assignee": 8}, format="json")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=10)

        assert response.status_code == 403
        assert response.data == {"error": "Forbidden"}
        mock_service.update_issue.assert_not_called()

    def test_patch_assignment_returns_400_when_service_validation_fails(self, api_factory, auth_user):
        mock_service = Mock()
        mock_service.update_issue.side_effect = ValidationError("assignee_id=999 does not exist.")

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.IssueWriteSerializer"
        ) as write_serializer_cls:
            serializer = Mock()
            serializer.validated_data = {"assignee": SimpleNamespace(id=999, pk=999)}
            serializer.is_valid.return_value = True
            write_serializer_cls.return_value = serializer

            request = api_factory.patch("/api/issues/10/", {"assignee": 999}, format="json")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=10)

        assert response.status_code == 400
        assert response.data == {"error": "assignee_id=999 does not exist."}
