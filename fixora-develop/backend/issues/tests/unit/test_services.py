"""
Unit tests for issues services.

These tests keep the service fast by mocking repository and validator
dependencies while still covering orchestration and permission logic.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from common.exceptions import NotFoundError, PermissionDeniedError, ValidationError
from issues.models import Issue
from issues.services import IssueService


@pytest.fixture
def issue_service() -> IssueService:
    """Return an IssueService with mocked dependencies."""
    service = IssueService()
    service.repository = Mock()
    service.user_repository = Mock()
    service.validator = Mock()
    return service


@pytest.fixture
def issue_stub() -> SimpleNamespace:
    """Return a lightweight issue-like object."""
    return SimpleNamespace(
        id=10,
        title="Broken login",
        reporter_id=3,
        assignee_id=8,
        tags=["bug", "backend"],
    )


class TestIssueService:
    """Test IssueService orchestration and permission behaviour."""

    def test_create_issue_validates_and_creates_issue(self, issue_service, issue_stub):
        data = {"title": "Broken login", "priority": Issue.Priority.HIGH}
        issue_service.repository.create.return_value = issue_stub

        result = issue_service.create_issue(data)

        issue_service.validator.validate_create.assert_called_once_with(data)
        issue_service.repository.create.assert_called_once_with(**data)
        assert result is issue_stub

    def test_get_issue_by_id_returns_issue_when_found(self, issue_service, issue_stub):
        issue_service.repository.get_by_id.return_value = issue_stub

        result = issue_service.get_issue_by_id(10)

        issue_service.validator.validate_issue_id.assert_called_once_with(10)
        issue_service.repository.get_by_id.assert_called_once_with(10, include_deleted=False)
        assert result is issue_stub

    def test_get_issue_by_id_raises_not_found_when_missing(self, issue_service):
        issue_service.repository.get_by_id.return_value = None

        with pytest.raises(NotFoundError):
            issue_service.get_issue_by_id(404, include_deleted=True)

        issue_service.repository.get_by_id.assert_called_once_with(404, include_deleted=True)

    def test_list_issues_validates_filters_and_returns_queryset(self, issue_service):
        queryset = object()
        issue_service.repository.list.return_value = queryset

        result = issue_service.list_issues(
            status=Issue.Status.TO_DO,
            priority=Issue.Priority.MEDIUM,
            assignee=5,
            reporter=7,
            q="login",
            include_deleted=True,
        )

        issue_service.validator.validate_list_filters.assert_called_once_with(
            status=Issue.Status.TO_DO,
            priority=Issue.Priority.MEDIUM,
            assignee=5,
            reporter=7,
            q="login",
        )
        issue_service.repository.list.assert_called_once_with(
            status=Issue.Status.TO_DO,
            priority=Issue.Priority.MEDIUM,
            assignee=5,
            reporter=7,
            q="login",
            include_deleted=True,
        )
        assert result is queryset

    def test_list_issues_does_not_call_repository_when_filters_invalid(self, issue_service):
        issue_service.validator.validate_list_filters.side_effect = ValidationError("Invalid status")

        with pytest.raises(ValidationError):
            issue_service.list_issues(status="INVALID")

        issue_service.repository.list.assert_not_called()

    def test_get_issues_by_status_delegates_to_repository(self, issue_service):
        queryset = object()
        issue_service.repository.list.return_value = queryset

        result = issue_service.get_issues_by_status(Issue.Status.RESOLVED, include_deleted=True)

        issue_service.validator.validate_status.assert_called_once_with(Issue.Status.RESOLVED)
        issue_service.repository.list.assert_called_once_with(
            status=Issue.Status.RESOLVED,
            include_deleted=True,
        )
        assert result is queryset

    def test_get_issues_by_assignee_delegates_to_repository(self, issue_service):
        queryset = object()
        issue_service.repository.list.return_value = queryset

        result = issue_service.get_issues_by_assignee(8)

        issue_service.validator.validate_assignee_id.assert_called_once_with(8)
        issue_service.repository.list.assert_called_once_with(assignee=8, include_deleted=False)
        assert result is queryset

    def test_get_issues_by_reporter_delegates_to_repository(self, issue_service):
        queryset = object()
        issue_service.repository.list.return_value = queryset

        result = issue_service.get_issues_by_reporter(3)

        issue_service.validator.validate_reporter_id.assert_called_once_with(3)
        issue_service.repository.list.assert_called_once_with(reporter=3, include_deleted=False)
        assert result is queryset

    def test_get_issues_by_priority_delegates_to_repository(self, issue_service):
        queryset = object()
        issue_service.repository.list.return_value = queryset

        result = issue_service.get_issues_by_priority(Issue.Priority.LOW)

        issue_service.validator.validate_priority.assert_called_once_with(Issue.Priority.LOW)
        issue_service.repository.list.assert_called_once_with(
            priority=Issue.Priority.LOW,
            include_deleted=False,
        )
        assert result is queryset

    def test_search_issues_delegates_to_repository(self, issue_service):
        queryset = object()
        issue_service.repository.list.return_value = queryset

        result = issue_service.search_issues("bug", include_deleted=True)

        issue_service.validator.validate_search_query.assert_called_once_with("bug")
        issue_service.repository.list.assert_called_once_with(q="bug", include_deleted=True)
        assert result is queryset

    def test_update_issue_validates_and_updates(self, issue_service, issue_stub):
        issue_service.repository.update.return_value = issue_stub
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)
        data = {"status": Issue.Status.IN_PROGRESS}

        result = issue_service.update_issue(10, data, include_deleted=True)

        issue_service.validator.validate_issue_id.assert_called_once_with(10)
        issue_service.validator.validate_update.assert_called_once_with(data)
        issue_service.get_issue_by_id.assert_called_once_with(10, include_deleted=True)
        issue_service.repository.update.assert_called_once_with(issue_stub, **data)
        assert result is issue_stub

    def test_enforce_update_permission_allows_reporter_for_allowed_fields(self, issue_service, issue_stub):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)

        issue_service.enforce_update_permission(
            issue_id=10,
            actor_user_id=3,
            data={"priority": Issue.Priority.HIGH},
        )

    def test_enforce_update_permission_allows_reporter_to_update_assignee(self, issue_service, issue_stub):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)

        issue_service.enforce_update_permission(
            issue_id=10,
            actor_user_id=3,
            data={"assignee": SimpleNamespace(pk=12)},
        )

    def test_enforce_update_permission_denies_assignee_for_allowed_fields(self, issue_service, issue_stub):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)

        with pytest.raises(PermissionDeniedError):
            issue_service.enforce_update_permission(
                issue_id=10,
                actor_user_id=8,
                data={
                    "title": "Updated title",
                    "description": "Updated description",
                    "status": Issue.Status.RESOLVED,
                    "priority": Issue.Priority.LOW,
                },
            )

    def test_enforce_update_permission_denies_other_users(self, issue_service, issue_stub):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)

        with pytest.raises(PermissionDeniedError):
            issue_service.enforce_update_permission(
                issue_id=10,
                actor_user_id=99,
                data={"status": Issue.Status.RESOLVED},
            )

    def test_enforce_update_permission_denies_disallowed_fields_for_reporter(
        self,
        issue_service,
        issue_stub,
    ):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)

        with pytest.raises(PermissionDeniedError):
            issue_service.enforce_update_permission(
                issue_id=10,
                actor_user_id=3,
                data={"due_date": date(2026, 3, 10)},
            )

    def test_enforce_delete_permission_allows_reporter_only(self, issue_service, issue_stub):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)

        issue_service.enforce_delete_permission(issue_id=10, actor_user_id=3)

        with pytest.raises(PermissionDeniedError):
            issue_service.enforce_delete_permission(issue_id=10, actor_user_id=8)

    def test_assign_issue_validates_and_updates_assignment(self, issue_service, issue_stub):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)
        issue_service.repository.update.return_value = issue_stub
        issue_service._validate_user_exists = Mock()

        result = issue_service.assign_issue(10, 12, include_deleted=True)

        issue_service.validator.validate_issue_id.assert_called_once_with(10)
        issue_service.validator.validate_assignee_id.assert_called_once_with(12)
        issue_service._validate_user_exists.assert_called_once_with(12, "assignee")
        issue_service.get_issue_by_id.assert_called_once_with(10, include_deleted=True)
        issue_service.repository.update.assert_called_once_with(issue_stub, assignee_id=12)
        assert result is issue_stub

    @pytest.mark.parametrize(
        ("method_name", "validator_name", "field_name", "value"),
        [
            ("change_issue_status", "validate_status", "status", Issue.Status.RESOLVED),
            ("change_issue_priority", "validate_priority", "priority", Issue.Priority.HIGH),
            ("update_due_date", "validate_due_date", "due_date", date(2026, 3, 10)),
        ],
    )
    def test_single_field_change_methods_delegate_to_repository(
        self,
        issue_service,
        issue_stub,
        method_name,
        validator_name,
        field_name,
        value,
    ):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)
        issue_service.repository.update.return_value = issue_stub

        result = getattr(issue_service, method_name)(10, value)

        getattr(issue_service.validator, validator_name).assert_called_once_with(value)
        issue_service.repository.update.assert_called_once_with(issue_stub, **{field_name: value})
        assert result is issue_stub

    def test_add_tags_merges_new_tags_without_duplicates(self, issue_service, issue_stub):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)
        issue_service.repository.update.return_value = issue_stub

        issue_service.add_tags(10, ["backend", "urgent"])

        issue_service.repository.update.assert_called_once_with(
            issue_stub,
            tags=["bug", "backend", "urgent"],
        )

    def test_remove_tags_removes_only_matching_tags(self, issue_service, issue_stub):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)
        issue_service.repository.update.return_value = issue_stub

        issue_service.remove_tags(10, ["backend", "missing"])

        issue_service.repository.update.assert_called_once_with(issue_stub, tags=["bug"])

    def test_soft_delete_issue_fetches_issue_and_soft_deletes(self, issue_service, issue_stub):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)

        issue_service.soft_delete_issue(10)

        issue_service.validator.validate_issue_id.assert_called_once_with(10)
        issue_service.get_issue_by_id.assert_called_once_with(10)
        issue_service.repository.soft_delete.assert_called_once_with(issue_stub)

    def test_delete_issue_fetches_issue_and_hard_deletes(self, issue_service, issue_stub):
        issue_service.get_issue_by_id = Mock(return_value=issue_stub)

        issue_service.delete_issue(10, include_deleted=True)

        issue_service.validator.validate_issue_id.assert_called_once_with(10)
        issue_service.get_issue_by_id.assert_called_once_with(10, include_deleted=True)
        issue_service.repository.delete.assert_called_once_with(issue_stub)

    def test_validate_user_references_checks_assignee_and_reporter_ids(self, issue_service):
        issue_service._validate_user_exists = Mock()
        payload = {"assignee_id": 8, "reporter": SimpleNamespace(pk=3)}

        issue_service._validate_user_references(payload)

        issue_service._validate_user_exists.assert_any_call(8, "assignee")
        issue_service._validate_user_exists.assert_any_call(3, "reporter")

    def test_validate_user_exists_raises_for_missing_user(self, issue_service):
        issue_service.user_repository.get_by_id.return_value = None

        with pytest.raises(ValidationError):
            issue_service._validate_user_exists(999, "assignee")

    @pytest.mark.parametrize(
        ("user_obj", "user_id", "expected"),
        [
            (None, 5, 5),
            (SimpleNamespace(pk=7), None, 7),
            (12, None, 12),
            (None, None, None),
        ],
    )
    def test_extract_user_id_supports_supported_payload_shapes(
        self,
        issue_service,
        user_obj,
        user_id,
        expected,
    ):
        result = issue_service._extract_user_id(
            user_obj=user_obj,
            user_id=user_id,
            field_name="assignee",
        )

        assert result == expected

    def test_extract_user_id_rejects_conflicting_user_reference_shapes(self, issue_service):
        with pytest.raises(ValidationError):
            issue_service._extract_user_id(
                user_obj=SimpleNamespace(pk=1),
                user_id=1,
                field_name="reporter",
            )

    def test_extract_user_id_rejects_invalid_user_id_type(self, issue_service):
        with pytest.raises(ValidationError):
            issue_service._extract_user_id(
                user_obj=None,
                user_id="bad",
                field_name="assignee",
            )

    def test_extract_user_id_rejects_invalid_user_object(self, issue_service):
        with pytest.raises(ValidationError):
            issue_service._extract_user_id(
                user_obj=object(),
                user_id=None,
                field_name="assignee",
            )
