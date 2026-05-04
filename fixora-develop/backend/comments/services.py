"""
comments/services.py

Business logic layer for comment operations.

Responsibilities:
- Validate target issue exists and is not soft-deleted before creating a comment.
- Delegate persistence to repositories.
"""

from datetime import timedelta
from typing import Any

from common.exceptions import NotFoundError, ValidationError
from comments.repositories import CommentRepository
from issues.repositories import IssueRepository
from django.utils import timezone


class CommentService:
    """Encapsulates comment-related business rules."""

    def __init__(self) -> None:
        self.comment_repository = CommentRepository()
        self.issue_repository = IssueRepository()

    def create_comment(self, *, issue_id: int, author: Any, text: str):
        """
        Create a new comment on an issue.

        Raises:
            NotFoundError: if the issue does not exist.
            ValidationError: if the issue is soft-deleted.
            ValidationError: if duplicate comment detected within cooldown window.
        """
        issue = self.issue_repository.get_by_id(issue_id, include_deleted=True)
        if issue is None:
            raise NotFoundError("Issue not found.")

        if getattr(issue, "is_deleted", False):
            raise ValidationError("Cannot comment on a deleted issue.")

        # Prevent duplicate spam: block same user posting identical text on same issue within 5 minutes
        last_comment = self.comment_repository.get_last_by_user_issue(
            issue_id=issue_id, user_id=author.id
        )
        if last_comment:
            within_window = timezone.now() - last_comment.created_at <= timedelta(minutes=5)
            if within_window and last_comment.text.strip() == text.strip():
                raise ValidationError("Duplicate comment detected. Please wait before reposting.")

        return self.comment_repository.create(issue=issue, author=author, text=text)

    def get_comments_by_issue(self, issue_id: int):
        """Return all comments for the given issue ID."""
        return self.comment_repository.list_by_issue(issue_id)

    def get_comment_by_id(self, comment_id: int):
        """
        Return a single comment by ID.

        Raises:
            NotFoundError: if the comment does not exist.
        """
        comment = self.comment_repository.get_by_id(comment_id)
        if comment is None:
            raise NotFoundError("Comment not found.")
        return comment
