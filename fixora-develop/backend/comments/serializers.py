"""
comments/serializers.py

Serializers for Comment API endpoints.
"""

from rest_framework import serializers

from accounts.serializers import UserMiniSerializer
from comments.models import Comment
from issues.models import Issue


class IssueMinimalSerializer(serializers.ModelSerializer):
    """
    Minimal issue info for comment responses.
    
    Shows just enough info to identify which issue was commented on.
    """

    class Meta:
        model = Issue
        fields = ['id', 'title']
        read_only_fields = fields


class CommentSerializer(serializers.ModelSerializer):
    """
    Full comment serializer for API responses.
    
    Includes nested author and issue details.
    Used for:
    - GET /api/comments/{id}/
    - POST /api/comments/ (response)
    - GET /api/comments/?issue_id=5
    """

    author = UserMiniSerializer(read_only=True)
    issue = IssueMinimalSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = [
            'id',
            'issue',
            'author',
            'text',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'issue',
            'author',
            'created_at',
        ]


class CreateCommentSerializer(serializers.Serializer):
    """
    Serializer for creating comments.
    
    Used for POST /api/comments/
    
    Only validates input fields (issue_id, text).
    Author is extracted from request.user by the view.
    Business logic (validation) is handled by the service layer.
    """

    issue_id = serializers.IntegerField(
        help_text="ID of the issue to comment on",
    )
    
    text = serializers.CharField(
        min_length=1,
        max_length=10000,
        help_text="Comment content (1-10000 characters)",
    )

    def validate_issue_id(self, value: int) -> int:
        """
        Validate that issue exists and is not deleted.
        
        Args:
            value: The issue_id from request
        
        Returns:
            The validated issue_id
        
        Raises:
            ValidationError: If issue doesn't exist or is deleted
        """
        try:
            issue = Issue.objects.get(pk=value)
        except Issue.DoesNotExist:
            raise serializers.ValidationError(
                f"Issue with id={value} does not exist."
            )
        
        if issue.is_deleted:
            raise serializers.ValidationError(
                f"Cannot comment on deleted issue (id={value})."
            )
        
        return value

    def validate_text(self, value: str) -> str:
        """
        Validate comment text is not blank.
        
        Args:
            value: The comment text
        
        Returns:
            The stripped text
        
        Raises:
            ValidationError: If text is empty or whitespace-only
        """
        if not value.strip():
            raise serializers.ValidationError(
                "Comment text cannot be blank."
            )
        
        return value.strip()