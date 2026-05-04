"""
Integration-style tests for issue CRUD API behaviour.

These tests exercise the view layer with mocked services/serializers so they
stay fast and deterministic under the lightweight issue test settings.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from rest_framework.test import APIRequestFactory, force_authenticate

from common.exceptions import NotFoundError, PermissionDeniedError, ValidationError
from issues.views import IssueDetailView, IssueListCreateView


@pytest.fixture
def api_factory() -> APIRequestFactory:
    """Return an API request factory."""
    return APIRequestFactory()


@pytest.fixture
def auth_user() -> SimpleNamespace:
    """Return a lightweight authenticated user object."""
    return SimpleNamespace(id=21, pk=21, is_authenticated=True)


@pytest.fixture
def issue_payload() -> dict:
    """Return a representative issue payload."""
    return {
        "title": "Broken login",
        "description": "Users cannot sign in",
        "priority": "HIGH",
        "status": "TO_DO",
        "tags": ["bug"],
    }


class TestIssueCrudAPI:
    """Test CRUD API behaviour for issues."""

    def test_create_issue_success(self, api_factory, auth_user, issue_payload):
        mock_service = Mock()
        issue = SimpleNamespace(id=10, title="Broken login")
        mock_service.create_issue.return_value = issue

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.StandardPagination"
        ), patch("issues.views.IssueWriteSerializer") as write_serializer_cls, patch(
            "issues.views.IssueReadSerializer"
        ) as read_serializer_cls:
            serializer = Mock()
            serializer.validated_data = dict(issue_payload)
            serializer.is_valid.return_value = True
            write_serializer_cls.return_value = serializer
            read_serializer_cls.return_value.data = {"id": 10, "title": "Broken login"}

            request = api_factory.post("/api/issues/", issue_payload, format="json")
            force_authenticate(request, user=auth_user)

            response = IssueListCreateView.as_view()(request)

        assert response.status_code == 201
        call_payload = mock_service.create_issue.call_args.args[0]
        assert call_payload["title"] == "Broken login"
        assert call_payload["reporter"] is auth_user
        assert response.data == {"id": 10, "title": "Broken login"}

    def test_create_issue_returns_400_when_service_validation_fails(
        self,
        api_factory,
        auth_user,
        issue_payload,
    ):
        mock_service = Mock()
        mock_service.create_issue.side_effect = ValidationError("Invalid assignee")

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.StandardPagination"
        ), patch("issues.views.IssueWriteSerializer") as write_serializer_cls:
            serializer = Mock()
            serializer.validated_data = dict(issue_payload)
            serializer.is_valid.return_value = True
            write_serializer_cls.return_value = serializer

            request = api_factory.post("/api/issues/", issue_payload, format="json")
            force_authenticate(request, user=auth_user)

            response = IssueListCreateView.as_view()(request)

        assert response.status_code == 400
        assert response.data == {"error": "Invalid assignee"}

    def test_get_issue_detail_success(self, api_factory, auth_user):
        mock_service = Mock()
        issue = SimpleNamespace(id=15, title="Broken login")
        mock_service.get_issue_by_id.return_value = issue

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.IssueReadSerializer"
        ) as read_serializer_cls:
            read_serializer_cls.return_value.data = {"id": 15, "title": "Broken login"}

            request = api_factory.get("/api/issues/15/")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=15)

        assert response.status_code == 200
        mock_service.get_issue_by_id.assert_called_once_with(15)
        assert response.data == {"id": 15, "title": "Broken login"}

    def test_get_issue_detail_returns_404_when_missing(self, api_factory, auth_user):
        mock_service = Mock()
        mock_service.get_issue_by_id.side_effect = NotFoundError("Issue not found.")

        with patch("issues.views.IssueService", return_value=mock_service):
            request = api_factory.get("/api/issues/999/")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=999)

        assert response.status_code == 404
        assert response.data == {"error": "Issue not found."}

    def test_patch_issue_success(self, api_factory, auth_user):
        mock_service = Mock()
        updated_issue = SimpleNamespace(id=10, title="Updated title")
        mock_service.update_issue.return_value = updated_issue

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.IssueWriteSerializer"
        ) as write_serializer_cls, patch("issues.views.IssueReadSerializer") as read_serializer_cls:
            serializer = Mock()
            serializer.validated_data = {"title": "Updated title"}
            serializer.is_valid.return_value = True
            write_serializer_cls.return_value = serializer
            read_serializer_cls.return_value.data = {"id": 10, "title": "Updated title"}

            request = api_factory.patch("/api/issues/10/", {"title": "Updated title"}, format="json")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=10)

        assert response.status_code == 200
        write_serializer_cls.assert_called_once_with(data={"title": "Updated title"}, partial=True)
        mock_service.enforce_update_permission.assert_called_once_with(
            issue_id=10,
            actor_user_id=auth_user.id,
            data={"title": "Updated title"},
        )
        mock_service.update_issue.assert_called_once_with(issue_id=10, data={"title": "Updated title"})

    def test_put_issue_uses_full_update_mode(self, api_factory, auth_user, issue_payload):
        mock_service = Mock()
        updated_issue = SimpleNamespace(id=10, title="Broken login")
        mock_service.update_issue.return_value = updated_issue

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.IssueWriteSerializer"
        ) as write_serializer_cls, patch("issues.views.IssueReadSerializer") as read_serializer_cls:
            serializer = Mock()
            serializer.validated_data = dict(issue_payload)
            serializer.is_valid.return_value = True
            write_serializer_cls.return_value = serializer
            read_serializer_cls.return_value.data = {"id": 10, "title": "Broken login"}

            request = api_factory.put("/api/issues/10/", issue_payload, format="json")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=10)

        assert response.status_code == 200
        write_serializer_cls.assert_called_once_with(data=issue_payload, partial=False)

    def test_update_issue_returns_403_when_permission_denied(self, api_factory, auth_user):
        mock_service = Mock()
        mock_service.enforce_update_permission.side_effect = PermissionDeniedError("Forbidden")

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.IssueWriteSerializer"
        ) as write_serializer_cls:
            serializer = Mock()
            serializer.validated_data = {"title": "Updated title"}
            serializer.is_valid.return_value = True
            write_serializer_cls.return_value = serializer

            request = api_factory.patch("/api/issues/10/", {"title": "Updated title"}, format="json")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=10)

        assert response.status_code == 403
        assert response.data == {"error": "Forbidden"}
        mock_service.update_issue.assert_not_called()

    def test_update_issue_returns_400_when_service_validation_fails(self, api_factory, auth_user):
        mock_service = Mock()
        mock_service.update_issue.side_effect = ValidationError("Invalid update")

        with patch("issues.views.IssueService", return_value=mock_service), patch(
            "issues.views.IssueWriteSerializer"
        ) as write_serializer_cls:
            serializer = Mock()
            serializer.validated_data = {"status": "TO_DO"}
            serializer.is_valid.return_value = True
            write_serializer_cls.return_value = serializer

            request = api_factory.patch("/api/issues/10/", {"status": "TO_DO"}, format="json")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=10)

        assert response.status_code == 400
        assert response.data == {"error": "Invalid update"}

    def test_delete_issue_success(self, api_factory, auth_user):
        mock_service = Mock()

        with patch("issues.views.IssueService", return_value=mock_service):
            request = api_factory.delete("/api/issues/10/")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=10)

        assert response.status_code == 204
        mock_service.enforce_delete_permission.assert_called_once_with(
            issue_id=10,
            actor_user_id=auth_user.id,
        )
        mock_service.soft_delete_issue.assert_called_once_with(10)

    def test_delete_issue_returns_404_when_missing(self, api_factory, auth_user):
        mock_service = Mock()
        mock_service.enforce_delete_permission.side_effect = NotFoundError("Issue not found.")

        with patch("issues.views.IssueService", return_value=mock_service):
            request = api_factory.delete("/api/issues/99/")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=99)

        assert response.status_code == 404
        assert response.data == {"error": "Issue not found."}

    def test_delete_issue_returns_403_when_forbidden(self, api_factory, auth_user):
        mock_service = Mock()
        mock_service.enforce_delete_permission.side_effect = PermissionDeniedError("Forbidden")

        with patch("issues.views.IssueService", return_value=mock_service):
            request = api_factory.delete("/api/issues/10/")
            force_authenticate(request, user=auth_user)

            response = IssueDetailView.as_view()(request, issue_id=10)

        assert response.status_code == 403
        assert response.data == {"error": "Forbidden"}
