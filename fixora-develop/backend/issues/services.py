"""
Service layer for issue-related business logic.
Orchestrates repository access for the Issue model.
"""

from __future__ import annotations

from datetime import date
import logging
from typing import Any, Optional

from django.db.models import QuerySet

from accounts.repositories import UserRepository
from common.exceptions import NotFoundError, PermissionDeniedError, ValidationError
from issues.models import Issue
from issues.repositories import IssueRepository
from issues.validators import IssueValidator

logger = logging.getLogger(__name__)


class IssueService:
    """Service class for Issue operations."""
    UPDATE_PERMISSION_ALLOWED_FIELDS = {
        "title",
        "description",
        "status",
        "priority",
        "assignee",
        "assignee_id",
    }

    def __init__(self) -> None:
        self.repository = IssueRepository()
        self.user_repository = UserRepository()
        self.validator = IssueValidator()

    def create_issue(self, data: dict[str, Any]) -> Issue:
        """Create and return a new issue."""
        self.validator.validate_create(data)
        self._validate_user_references(data)
        issue = self.repository.create(**data)
        logger.info("Issue created via service id=%s", issue.id)
        return issue

    def get_issue_by_id(self, issue_id: int, include_deleted: bool = False) -> Issue:
        """Return an issue by ID or raise if it does not exist."""
        self.validator.validate_issue_id(issue_id)
        issue = self.repository.get_by_id(issue_id, include_deleted=include_deleted)
        if issue is None:
            logger.warning("Issue not found id=%s include_deleted=%s", issue_id, include_deleted)
            raise NotFoundError(f"Issue with id={issue_id} not found.")
        return issue

    def list_issues(
        self,
        *,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        assignee: Optional[int] = None,
        reporter: Optional[int] = None,
        q: Optional[str] = None,
        include_deleted: bool = False,
    ) -> QuerySet[Issue]:
        """Return a filtered queryset of issues."""
        logger.info(
            "List issues status=%s priority=%s assignee=%s reporter=%s q=%s include_deleted=%s",
            status,
            priority,
            assignee,
            reporter,
            q,
            include_deleted,
        )
        self.validator.validate_list_filters(
            status=status,
            priority=priority,
            assignee=assignee,
            reporter=reporter,
            q=q,
        )
        queryset = self.repository.list(
            status=status,
            priority=priority,
            assignee=assignee,
            reporter=reporter,
            q=q,
            include_deleted=include_deleted,
        )
        return queryset

    def get_issues_by_status(
        self,
        status: str,
        *,
        include_deleted: bool = False,
    ) -> QuerySet[Issue]:
        """Return issues filtered by status."""
        self.validator.validate_status(status)
        logger.info("List issues by status status=%s include_deleted=%s", status, include_deleted)
        return self.repository.list(
            status=status,
            include_deleted=include_deleted,
        )

    def get_issues_by_assignee(
        self,
        assignee_id: int,
        *,
        include_deleted: bool = False,
    ) -> QuerySet[Issue]:
        """Return issues filtered by assignee."""
        self.validator.validate_assignee_id(assignee_id)
        logger.info("List issues by assignee assignee_id=%s include_deleted=%s", assignee_id, include_deleted)
        return self.repository.list(
            assignee=assignee_id,
            include_deleted=include_deleted,
        )

    def get_issues_by_reporter(
        self,
        reporter_id: int,
        *,
        include_deleted: bool = False,
    ) -> QuerySet[Issue]:
        """Return issues filtered by reporter."""
        self.validator.validate_reporter_id(reporter_id)
        logger.info("List issues by reporter reporter_id=%s include_deleted=%s", reporter_id, include_deleted)
        return self.repository.list(
            reporter=reporter_id,
            include_deleted=include_deleted,
        )

    def get_issues_by_priority(
        self,
        priority: str,
        *,
        include_deleted: bool = False,
    ) -> QuerySet[Issue]:
        """Return issues filtered by priority."""
        self.validator.validate_priority(priority)
        logger.info("List issues by priority priority=%s include_deleted=%s", priority, include_deleted)
        return self.repository.list(
            priority=priority,
            include_deleted=include_deleted,
        )

    def search_issues(
        self,
        query: str,
        *,
        include_deleted: bool = False,
    ) -> QuerySet[Issue]:
        """Return issues matching the repository search filter."""
        self.validator.validate_search_query(query)
        logger.info("Search issues query=%s include_deleted=%s", query, include_deleted)
        return self.repository.list(
            q=query,
            include_deleted=include_deleted,
        )

    def update_issue(
        self,
        issue_id: int,
        data: dict[str, Any],
        include_deleted: bool = False,
    ) -> Issue:
        """Update an existing issue and return it."""
        self.validator.validate_issue_id(issue_id)
        self.validator.validate_update(data)
        self._validate_user_references(data)
        issue = self.get_issue_by_id(issue_id, include_deleted=include_deleted)
        updated = self.repository.update(issue, **data)
        logger.info("Issue updated via service id=%s", issue_id)
        return updated

    def enforce_update_permission(
        self,
        *,
        issue_id: int,
        actor_user_id: int,
        data: dict[str, Any],
        include_deleted: bool = False,
    ) -> None:
        """
        Enforce issue update permissions.

        Rules:
        - Only the reporter can update issue fields.
        - Allowed fields are limited to title, description, status, priority,
          and assignee.
        """
        issue = self.get_issue_by_id(issue_id, include_deleted=include_deleted)

        if actor_user_id != issue.reporter_id:
            logger.warning(
                "Update permission denied issue_id=%s actor_user_id=%s reporter_id=%s fields=%s",
                issue_id,
                actor_user_id,
                issue.reporter_id,
                ",".join(sorted(data.keys())),
            )
            raise PermissionDeniedError("You do not have permission to update this issue.")

        attempted_fields = set(data.keys())
        disallowed_fields = attempted_fields - self.UPDATE_PERMISSION_ALLOWED_FIELDS
        if not disallowed_fields:
            return

        logger.warning(
            "Update fields denied issue_id=%s actor_user_id=%s fields=%s disallowed=%s",
            issue_id,
            actor_user_id,
            ",".join(sorted(data.keys())),
            ",".join(sorted(disallowed_fields)),
        )
        raise PermissionDeniedError(
            "You can only update title, description, status, priority, and assignee."
        )

    def enforce_delete_permission(
        self,
        *,
        issue_id: int,
        actor_user_id: int,
        include_deleted: bool = False,
    ) -> None:
        """Only reporter can delete an issue."""
        issue = self.get_issue_by_id(issue_id, include_deleted=include_deleted)
        if issue.reporter_id == actor_user_id:
            return

        logger.warning(
            "Delete permission denied issue_id=%s actor_user_id=%s reporter_id=%s",
            issue_id,
            actor_user_id,
            issue.reporter_id,
        )
        raise PermissionDeniedError("You do not have permission to delete this issue.")

    def assign_issue(
        self,
        issue_id: int,
        assignee_id: Optional[int],
        *,
        include_deleted: bool = False,
    ) -> Issue:
        """Assign or unassign an issue."""
        self.validator.validate_issue_id(issue_id)
        self.validator.validate_assignee_id(assignee_id)
        self._validate_user_exists(assignee_id, "assignee")
        issue = self.get_issue_by_id(issue_id, include_deleted=include_deleted)
        updated = self.repository.update(issue, assignee_id=assignee_id)
        logger.info("Issue assignment changed id=%s assignee_id=%s", issue_id, assignee_id)
        return updated

    def change_issue_status(
        self,
        issue_id: int,
        status: str,
        *,
        include_deleted: bool = False,
    ) -> Issue:
        """Change the status of an issue."""
        self.validator.validate_issue_id(issue_id)
        self.validator.validate_status(status)
        issue = self.get_issue_by_id(issue_id, include_deleted=include_deleted)
        updated = self.repository.update(issue, status=status)
        logger.info("Issue status changed id=%s status=%s", issue_id, status)
        return updated

    def change_issue_priority(
        self,
        issue_id: int,
        priority: str,
        *,
        include_deleted: bool = False,
    ) -> Issue:
        """Change the priority of an issue."""
        self.validator.validate_issue_id(issue_id)
        self.validator.validate_priority(priority)
        issue = self.get_issue_by_id(issue_id, include_deleted=include_deleted)
        updated = self.repository.update(issue, priority=priority)
        logger.info("Issue priority changed id=%s priority=%s", issue_id, priority)
        return updated

    def update_due_date(
        self,
        issue_id: int,
        due_date: Optional[date],
        *,
        include_deleted: bool = False,
    ) -> Issue:
        """Update the due date of an issue."""
        self.validator.validate_issue_id(issue_id)
        self.validator.validate_due_date(due_date)
        issue = self.get_issue_by_id(issue_id, include_deleted=include_deleted)
        updated = self.repository.update(issue, due_date=due_date)
        logger.info("Issue due_date changed id=%s due_date=%s", issue_id, due_date)
        return updated

    def add_tags(
        self,
        issue_id: int,
        tags: list[str],
        *,
        include_deleted: bool = False,
    ) -> Issue:
        """Add tags to an issue without duplicating existing values."""
        self.validator.validate_issue_id(issue_id)
        self.validator.validate_tags(tags)
        issue = self.get_issue_by_id(issue_id, include_deleted=include_deleted)
        updated_tags = list(issue.tags or [])
        for tag in tags:
            if tag not in updated_tags:
                updated_tags.append(tag)
        updated = self.repository.update(issue, tags=updated_tags)
        logger.info("Issue tags added id=%s added_count=%s", issue_id, len(tags))
        return updated

    def remove_tags(
        self,
        issue_id: int,
        tags: list[str],
        *,
        include_deleted: bool = False,
    ) -> Issue:
        """Remove matching tags from an issue."""
        self.validator.validate_issue_id(issue_id)
        self.validator.validate_tags(tags)
        issue = self.get_issue_by_id(issue_id, include_deleted=include_deleted)
        updated_tags = [tag for tag in issue.tags if tag not in tags]
        updated = self.repository.update(issue, tags=updated_tags)
        logger.info("Issue tags removed id=%s removed_count=%s", issue_id, len(tags))
        return updated

    def soft_delete_issue(self, issue_id: int) -> None:
        """Soft-delete an issue."""
        self.validator.validate_issue_id(issue_id)
        issue = self.get_issue_by_id(issue_id)
        self.repository.soft_delete(issue)
        logger.info("Issue soft-deleted via service id=%s", issue_id)

    def delete_issue(self, issue_id: int, include_deleted: bool = False) -> None:
        """Hard-delete an issue."""
        self.validator.validate_issue_id(issue_id)
        issue = self.get_issue_by_id(issue_id, include_deleted=include_deleted)
        self.repository.delete(issue)
        logger.info("Issue hard-deleted via service id=%s", issue_id)

    def _validate_user_references(self, data: dict[str, Any]) -> None:
        """Validate referenced user IDs before persisting issue data."""
        assignee_id = self._extract_user_id(
            user_obj=data.get("assignee"),
            user_id=data.get("assignee_id"),
            field_name="assignee",
        )
        reporter_id = self._extract_user_id(
            user_obj=data.get("reporter"),
            user_id=data.get("reporter_id"),
            field_name="reporter",
        )

        self._validate_user_exists(assignee_id, "assignee")
        self._validate_user_exists(reporter_id, "reporter")

    def _validate_user_exists(self, user_id: Optional[int], field_name: str) -> None:
        """Raise validation error if a referenced user ID does not exist."""
        if user_id is None:
            return

        if self.user_repository.get_by_id(user_id) is None:
            logger.warning("Invalid user reference %s_id=%s", field_name, user_id)
            raise ValidationError(f"{field_name}_id={user_id} does not exist.")

    def _extract_user_id(
        self,
        *,
        user_obj: Any,
        user_id: Any,
        field_name: str,
    ) -> Optional[int]:
        """Normalize user reference payload to a numeric user id."""
        if user_obj is not None and user_id is not None:
            raise ValidationError(f"Provide either {field_name} or {field_name}_id, not both.")

        if user_id is not None:
            if not isinstance(user_id, int):
                raise ValidationError(f"{field_name}_id must be a positive integer.")
            return user_id

        if user_obj is None:
            return None

        if hasattr(user_obj, "pk") and isinstance(user_obj.pk, int):
            return user_obj.pk

        if isinstance(user_obj, int):
            return user_obj

        raise ValidationError(f"{field_name} must be a user instance or integer id.")
