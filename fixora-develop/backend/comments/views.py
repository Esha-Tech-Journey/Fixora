"""
comments/views.py

DRF ViewSet exposing comment endpoints:
- POST /api/comments/              → create (rate limited 30/min per user)
- GET  /api/comments/?issue_id=ID  → list comments for an issue
- GET  /api/comments/{id}/         → retrieve a single comment

All endpoints require authentication; author is always request.user.
"""

from typing import Any

from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from comments.services import CommentService
from comments.serializers import CommentSerializer, CreateCommentSerializer
from common.exceptions import ValidationError
from common.throttling import CreateRateThrottle


class CommentViewSet(viewsets.ViewSet):
    """
    Comment API endpoints.

    Note: author is always taken from request.user.
    """

    permission_classes = [IsAuthenticated]

    def __init__(self, comment_service: CommentService | None = None, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.comment_service = comment_service or CommentService()

    def get_throttles(self):
        # Apply create throttle only to create action
        if getattr(self, "action", None) == "create":
            return [CreateRateThrottle()]
        return []

    def create(self, request: Request) -> Response:
        serializer = CreateCommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        comment = self.comment_service.create_comment(
            issue_id=serializer.validated_data["issue_id"],
            author=request.user,
            text=serializer.validated_data["text"],
        )

        return Response(
            CommentSerializer(comment).data,
            status=status.HTTP_201_CREATED,
        )

    def list(self, request: Request) -> Response:
        issue_id_raw = request.query_params.get("issue_id")
        if issue_id_raw is None:
            raise ValidationError("issue_id query parameter is required.")
        try:
            issue_id = int(issue_id_raw)
        except (TypeError, ValueError):
            raise ValidationError("issue_id must be an integer.")

        comments = self.comment_service.get_comments_by_issue(issue_id)
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)

    def retrieve(self, request: Request, pk: str | None = None) -> Response:
        comment = self.comment_service.get_comment_by_id(int(pk))
        return Response(CommentSerializer(comment).data)
