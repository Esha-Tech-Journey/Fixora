"""
Business-rule validators for issue data.

These validators are designed to run before service-layer operations so
invalid issue input does not reach the repository layer.
"""

from __future__ import annotations

from datetime import date
from typing import Any, Optional

from common.exceptions import ValidationError
from common.validators import validate_not_blank
from issues.models import Issue


class IssueValidator:
    """Validates issue payloads and issue-related filter inputs."""

    CREATE_ALLOWED_FIELDS = {
        "title",
        "description",
        "priority",
        "status",
        "tags",
        "reporter",
        "reporter_id",
        "assignee",
        "assignee_id",
        "due_date",
    }

    UPDATE_ALLOWED_FIELDS = {
        "title",
        "description",
        "priority",
        "status",
        "tags",
        "reporter",
        "reporter_id",
        "assignee",
        "assignee_id",
        "due_date",
    }

    def validate_create(self, data: dict[str, Any]) -> None:
        """Validate payload used to create an issue."""
        self._validate_data_keys(data, self.CREATE_ALLOWED_FIELDS)

        if "title" not in data:
            raise ValidationError("title is required.")

        self._validate_title(data.get("title"))
        self._validate_description(data.get("description"))
        self._validate_priority(data.get("priority"))
        self._validate_status(data.get("status"))
        self._validate_tags(data.get("tags"))
        self._validate_user_reference(data.get("reporter"), data.get("reporter_id"), "reporter")
        self._validate_user_reference(data.get("assignee"), data.get("assignee_id"), "assignee")
        self._validate_due_date(data.get("due_date"))

    def validate_update(self, data: dict[str, Any]) -> None:
        """Validate payload used to partially update an issue."""
        if not data:
            raise ValidationError("Update data cannot be empty.")

        self._validate_data_keys(data, self.UPDATE_ALLOWED_FIELDS)

        if "title" in data:
            self._validate_title(data.get("title"))
        if "description" in data:
            self._validate_description(data.get("description"))
        if "priority" in data:
            self._validate_priority(data.get("priority"))
        if "status" in data:
            self._validate_status(data.get("status"))
        if "tags" in data:
            self._validate_tags(data.get("tags"))
        if "due_date" in data:
            self._validate_due_date(data.get("due_date"))
        if "reporter" in data or "reporter_id" in data:
            self._validate_user_reference(data.get("reporter"), data.get("reporter_id"), "reporter")
        if "assignee" in data or "assignee_id" in data:
            self._validate_user_reference(data.get("assignee"), data.get("assignee_id"), "assignee")

    def validate_list_filters(
        self,
        *,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        assignee: Optional[int] = None,
        reporter: Optional[int] = None,
        q: Optional[str] = None,
    ) -> None:
        """Validate supported issue-list filters."""
        self._validate_status(status)
        self._validate_priority(priority)
        self._validate_user_id(assignee, "assignee")
        self._validate_user_id(reporter, "reporter")
        self._validate_search_query(q)

    def validate_issue_id(self, issue_id: int) -> None:
        """Validate an issue primary key."""
        if not isinstance(issue_id, int) or issue_id <= 0:
            raise ValidationError("issue_id must be a positive integer.")

    def validate_status(self, status: str) -> None:
        """Validate a single status value."""
        self._validate_status(status, required=True)

    def validate_priority(self, priority: str) -> None:
        """Validate a single priority value."""
        self._validate_priority(priority, required=True)

    def validate_assignee_id(self, assignee_id: Optional[int]) -> None:
        """Validate assignee ID input."""
        self._validate_user_id(assignee_id, "assignee", allow_none=True)

    def validate_reporter_id(self, reporter_id: Optional[int]) -> None:
        """Validate reporter ID input."""
        self._validate_user_id(reporter_id, "reporter", allow_none=True)

    def validate_due_date(self, due_date: Optional[date]) -> None:
        """Validate due date input."""
        self._validate_due_date(due_date)

    def validate_tags(self, tags: list[str]) -> None:
        """Validate tags input."""
        self._validate_tags(tags, required=True)

    def validate_search_query(self, query: str) -> None:
        """Validate search query input."""
        self._validate_search_query(query, required=True)

    def _validate_data_keys(self, data: dict[str, Any], allowed_fields: set[str]) -> None:
        invalid_fields = set(data.keys()) - allowed_fields
        if invalid_fields:
            invalid_list = ", ".join(sorted(invalid_fields))
            raise ValidationError(f"Invalid field(s): {invalid_list}.")

    def _validate_title(self, title: Any) -> None:
        if not isinstance(title, str):
            raise ValidationError("title must be a string.")
        validate_not_blank(title, "title")
        if len(title) > 200:
            raise ValidationError("title cannot exceed 200 characters.")

    def _validate_description(self, description: Any) -> None:
        if description is None:
            return
        if not isinstance(description, str):
            raise ValidationError("description must be a string.")
        if len(description) > 1000:
            raise ValidationError("description cannot exceed 1000 characters.")

    def _validate_priority(self, priority: Optional[str], required: bool = False) -> None:
        if priority is None:
            if required:
                raise ValidationError("priority is required.")
            return

        if not isinstance(priority, str):
            raise ValidationError("priority must be a string.")

        valid_priorities = {choice for choice, _ in Issue.Priority.choices}
        if priority not in valid_priorities:
            raise ValidationError("Invalid priority value.")

    def _validate_status(self, status: Optional[str], required: bool = False) -> None:
        if status is None:
            if required:
                raise ValidationError("status is required.")
            return

        if not isinstance(status, str):
            raise ValidationError("status must be a string.")

        valid_statuses = {choice for choice, _ in Issue.Status.choices}
        if status not in valid_statuses:
            raise ValidationError("Invalid status value.")

    def _validate_user_reference(
        self,
        user_obj: Any,
        user_id: Any,
        field_name: str,
    ) -> None:
        if user_obj is not None and user_id is not None:
            raise ValidationError(f"Provide either {field_name} or {field_name}_id, not both.")

        if user_id is not None:
            self._validate_user_id(user_id, field_name)

    def _validate_user_id(
        self,
        user_id: Optional[int],
        field_name: str,
        allow_none: bool = False,
    ) -> None:
        if user_id is None:
            if allow_none:
                return
            return

        if not isinstance(user_id, int) or user_id <= 0:
            raise ValidationError(f"{field_name}_id must be a positive integer.")

    def _validate_due_date(self, due_date: Optional[date]) -> None:
        if due_date is None:
            return

        if not isinstance(due_date, date):
            raise ValidationError("due_date must be a valid date.")

    def _validate_tags(self, tags: Any, required: bool = False) -> None:
        if tags is None:
            if required:
                raise ValidationError("tags are required.")
            return

        if not isinstance(tags, list):
            raise ValidationError("tags must be a list.")

        for tag in tags:
            if not isinstance(tag, str):
                raise ValidationError("Each tag must be a string.")
            validate_not_blank(tag, "tag")
            if len(tag) > 100:
                raise ValidationError("Each tag cannot exceed 100 characters.")

    def _validate_search_query(self, query: Optional[str], required: bool = False) -> None:
        if query is None:
            if required:
                raise ValidationError("query is required.")
            return

        if not isinstance(query, str):
            raise ValidationError("query must be a string.")

        validate_not_blank(query, "query")
