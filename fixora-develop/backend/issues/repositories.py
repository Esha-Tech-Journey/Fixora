"""
Repository layer for issue database operations.
Centralizes direct ORM access for the Issue model.
"""

from __future__ import annotations

import logging
from typing import Any, Optional

from django.db.models import Q, QuerySet

from issues.models import Issue

logger = logging.getLogger(__name__)


class IssueRepository:
    """Repository for Issue CRUD and filtered listing queries."""

    def __init__(self) -> None:
        self.model = Issue

    def create(self, **validated_data: Any) -> Issue:
        """Create and return a new issue."""
        issue = self.model.objects.create(**validated_data)
        logger.info("Created issue id=%s title=%s", issue.id, issue.title)
        return issue

    def get_by_id(self, issue_id: int, include_deleted: bool = False) -> Optional[Issue]:
        """Return issue by primary key, or None if not found."""
        queryset = self.model.objects.select_related("reporter", "assignee").all()
        if not include_deleted:
            queryset = queryset.filter(is_deleted=False)
        try:
            return queryset.get(pk=issue_id)
        except self.model.DoesNotExist:
            return None

    def list(
        self,
        *,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        assignee: Optional[int] = None,
        reporter: Optional[int] = None,
        q: Optional[str] = None,
        include_deleted: bool = False,
    ) -> QuerySet[Issue]:
        """
        Return filtered issue queryset.

        Notes:
        - `q` performs case-insensitive search on title and description,
          and exact tag matching.
        """
        queryset = self.model.objects.select_related("reporter", "assignee").all()

        if not include_deleted:
            queryset = queryset.filter(is_deleted=False)
        if status:
            queryset = queryset.filter(status=status)
        if priority:
            queryset = queryset.filter(priority=priority)
        if assignee is not None:
            queryset = queryset.filter(assignee_id=assignee)
        if reporter is not None:
            queryset = queryset.filter(reporter_id=reporter)
        if q:
            queryset = queryset.filter(
                Q(title__icontains=q)
                | Q(description__icontains=q)
                | Q(tags__overlap=[q])
            )

        return queryset

    def update(self, issue: Issue, **validated_data: Any) -> Issue:
        """Apply partial updates to an issue and persist changes."""
        for field, value in validated_data.items():
            setattr(issue, field, value)
        issue.save()
        logger.info(
            "Updated issue id=%s fields=%s",
            issue.id,
            ",".join(sorted(validated_data.keys())),
        )
        return issue

    def soft_delete(self, issue: Issue) -> None:
        """Mark an issue as deleted without removing row from DB."""
        issue.is_deleted = True
        issue.save(update_fields=["is_deleted", "updated_at"])
        logger.info("Soft-deleted issue id=%s", issue.id)

    def delete(self, issue: Issue) -> None:
        """Hard-delete an issue row."""
        issue_id = issue.id
        issue.delete()
        logger.info("Hard-deleted issue id=%s", issue_id)
