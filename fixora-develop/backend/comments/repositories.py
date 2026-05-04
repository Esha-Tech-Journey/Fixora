"""
comments/repositories.py

Repository layer for comment database operations.
Handles all direct database queries for Comment model.
"""

import logging
from typing import Optional

from django.db.models import QuerySet

from comments.models import Comment
from issues.models import Issue
from accounts.models import CustomUser

logger = logging.getLogger(__name__)


class CommentRepository:
    """
    Repository for Comment database operations.
    
    Provides methods for creating and retrieving comments.
    Comments cannot be edited or deleted (permanent discussion history).
    """

    def __init__(self) -> None:
        self.model = Comment

    def create(
        self,
        issue: Issue,
        author: CustomUser,
        text: str,
    ) -> Comment:
        """
        Create a new comment.
        
        Args:
            issue: The issue being commented on
            author: The user writing the comment
            text: The comment content
        
        Returns:
            The created Comment instance
        """
        comment = self.model.objects.create(
            issue=issue,
            author=author,
            text=text,
        )
        logger.info(
            "Created comment on issue #%s by user %s (comment id=%s)",
            issue.id,
            author.username,
            comment.pk,
        )
        return comment

    def get_by_id(self, comment_id: int) -> Optional[Comment]:
        """
        Retrieve comment by primary key.
        
        Args:
            comment_id: The comment's ID
        
        Returns:
            Comment instance if found, None otherwise
        """
        try:
            return self.model.objects.get(pk=comment_id)
        except self.model.DoesNotExist:
            return None

    def get_by_issue(self, issue_id: int) -> QuerySet:
        """
        Get all comments for a specific issue.
        
        Returns comments in chronological order (oldest first).
        This is for displaying the discussion thread.
        
        Args:
            issue_id: The issue's ID
        
        Returns:
            QuerySet of comments (already ordered by created_at)
        """
        return self.model.objects.filter(issue_id=issue_id)

    def list_by_issue(self, issue_id: int) -> QuerySet:
        """
        Alias for get_by_issue; kept for clarity with service naming.
        """
        return self.get_by_issue(issue_id)

    def get_all(self) -> QuerySet:
        """
        Get all comments.
        
        Returns:
            QuerySet of all comments (ordered by created_at)
        """
        return self.model.objects.all()

    def count_by_issue(self, issue_id: int) -> int:
        """
        Count how many comments an issue has.
        
        Useful for displaying "5 comments" without fetching all of them.
        
        Args:
            issue_id: The issue's ID
        
        Returns:
            Number of comments on this issue
        """
        return self.model.objects.filter(issue_id=issue_id).count()

    def get_last_by_user_issue(self, *, issue_id: int, user_id: int) -> Optional[Comment]:
        """
        Return the most recent comment by a user on a specific issue.
        """
        return (
            self.model.objects.filter(issue_id=issue_id, author_id=user_id)
            .order_by("-created_at")
            .first()
        )
