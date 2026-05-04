from django.db import models

# Create your models here.
"""
comments/models.py

Comment model for issue discussions.
Comments are permanent - no editing or deleting allowed.
"""

from django.conf import settings
from django.db import models

from issues.models import Issue


class Comment(models.Model):
    """
    Comment on an issue.
    
    Once posted, comments are permanent (no edit/delete).
    This ensures discussion history is preserved.
    """

    text = models.TextField(
        help_text="Comment content (required)",
    )
    
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
        help_text="User who wrote this comment",
    )
    
    issue = models.ForeignKey(
        Issue,
        on_delete=models.CASCADE,
        related_name="comments",
        help_text="Issue this comment belongs to",
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this comment was posted",
    )

    class Meta:
        db_table = "comments_comment"
        ordering = ["created_at"]  # Oldest first (chronological)
        verbose_name = "comment"
        verbose_name_plural = "comments"
        indexes = [
            models.Index(fields=["issue", "created_at"]),  # Fast lookup of comments for an issue
        ]

    def __str__(self) -> str:
        return f"Comment by {self.author.username} on Issue #{self.issue_id}"