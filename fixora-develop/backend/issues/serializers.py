"""
issues/serializers.py

Serializers for issue payload validation and API responses.
"""

from django.contrib.auth import get_user_model
from rest_framework import serializers

from accounts.serializers import UserMiniSerializer
from issues.models import Issue

User = get_user_model()


class IssueWriteSerializer(serializers.ModelSerializer):
    """
    Serializer for issue create/update payloads.

    `reporter` is intentionally read-only and should be set from request.user
    in the service/view layer.
    """

    assignee = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )
    tags = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False,
        default=list,
    )

    class Meta:
        model = Issue
        fields = [
            "title",
            "description",
            "priority",
            "status",
            "tags",
            "assignee",
            "due_date",
        ]

    def validate_tags(self, value: list[str]) -> list[str]:
        cleaned_tags = [tag.strip() for tag in value if tag and tag.strip()]
        return cleaned_tags


class IssueReadSerializer(serializers.ModelSerializer):
    """Serializer for issue list/detail responses."""

    reporter = UserMiniSerializer(read_only=True)
    assignee = UserMiniSerializer(read_only=True)

    class Meta:
        model = Issue
        fields = [
            "id",
            "title",
            "description",
            "priority",
            "status",
            "tags",
            "reporter",
            "assignee",
            "due_date",
            "created_at",
            "updated_at",
            "is_deleted",
        ]
        read_only_fields = fields


class IssueFilterSerializer(serializers.Serializer):
    """Serializer for validating issue list query params."""

    status = serializers.ChoiceField(
        choices=Issue.Status.choices,
        required=False,
    )
    priority = serializers.ChoiceField(
        choices=Issue.Priority.choices,
        required=False,
    )
    assignee = serializers.IntegerField(
        min_value=1,
        required=False,
    )
    q = serializers.CharField(
        required=False,
        allow_blank=False,
        max_length=200,
    )
