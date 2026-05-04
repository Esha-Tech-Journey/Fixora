"""
API endpoints for issue CRUD and filtered listing.
"""

import logging

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from common.exceptions import NotFoundError, PermissionDeniedError, ValidationError
from common.pagination import StandardPagination
from issues.serializers import (
    IssueFilterSerializer,
    IssueReadSerializer,
    IssueWriteSerializer,
)
from issues.services import IssueService

logger = logging.getLogger(__name__)


class IssueListCreateView(APIView):
    """Handle issue listing and creation."""

    permission_classes = [IsAuthenticated]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.issue_service = IssueService()
        self.paginator = StandardPagination()

    def get(self, request: Request) -> Response:
        """GET /api/issues/ with optional filters."""
        filter_serializer = IssueFilterSerializer(data=request.query_params)
        filter_serializer.is_valid(raise_exception=True)

        try:
            logger.info(
                "Issue list request user_id=%s filters=%s",
                request.user.id,
                dict(filter_serializer.validated_data),
            )
            issues = self.issue_service.list_issues(**filter_serializer.validated_data)
            page = self.paginator.paginate_queryset(issues, request, view=self)
            if page is not None:
                serialized_page = IssueReadSerializer(page, many=True).data
                logger.info("Issue list success user_id=%s page_count=%s", request.user.id, len(serialized_page))
                return self.paginator.get_paginated_response(serialized_page)

            data = IssueReadSerializer(issues, many=True).data
            logger.info("Issue list success user_id=%s count=%s", request.user.id, len(data))
            return Response(data)
        except ValidationError as exc:
            logger.warning("Issue list validation error user_id=%s error=%s", request.user.id, str(exc))
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    def post(self, request: Request) -> Response:
        """POST /api/issues/ create a new issue."""
        serializer = IssueWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        payload = dict(serializer.validated_data)
        payload["reporter"] = request.user

        try:
            logger.info(
                "Issue create request user_id=%s assignee=%s",
                request.user.id,
                payload.get("assignee"),
            )
            issue = self.issue_service.create_issue(payload)
            logger.info("Issue create success user_id=%s issue_id=%s", request.user.id, issue.id)
            return Response(
                IssueReadSerializer(issue).data,
                status=status.HTTP_201_CREATED,
            )
        except ValidationError as exc:
            logger.warning("Issue create validation error user_id=%s error=%s", request.user.id, str(exc))
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)


class IssueDetailView(APIView):
    """Handle single-issue operations by id."""

    permission_classes = [IsAuthenticated]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.issue_service = IssueService()

    def get(self, request: Request, issue_id: int) -> Response:
        """GET /api/issues/{id}/ return one issue."""
        try:
            logger.info("Issue detail request user_id=%s issue_id=%s", request.user.id, issue_id)
            issue = self.issue_service.get_issue_by_id(issue_id)
            return Response(IssueReadSerializer(issue).data)
        except NotFoundError as exc:
            logger.warning("Issue detail not found user_id=%s issue_id=%s", request.user.id, issue_id)
            return Response({"error": str(exc)}, status=status.HTTP_404_NOT_FOUND)

    def put(self, request: Request, issue_id: int) -> Response:
        """PUT /api/issues/{id}/ full update."""
        return self._update(request, issue_id, partial=False)

    def patch(self, request: Request, issue_id: int) -> Response:
        """PATCH /api/issues/{id}/ partial update."""
        return self._update(request, issue_id, partial=True)

    def delete(self, request: Request, issue_id: int) -> Response:
        """DELETE /api/issues/{id}/ soft delete issue."""
        try:
            logger.info("Issue delete request user_id=%s issue_id=%s", request.user.id, issue_id)
            self.issue_service.enforce_delete_permission(
                issue_id=issue_id,
                actor_user_id=request.user.id,
            )
            self.issue_service.soft_delete_issue(issue_id)
            logger.info("Issue delete success user_id=%s issue_id=%s", request.user.id, issue_id)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except NotFoundError as exc:
            logger.warning("Issue delete not found user_id=%s issue_id=%s", request.user.id, issue_id)
            return Response({"error": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        except PermissionDeniedError as exc:
            logger.warning("Issue delete forbidden user_id=%s issue_id=%s", request.user.id, issue_id)
            return Response({"error": str(exc)}, status=status.HTTP_403_FORBIDDEN)

    def _update(self, request: Request, issue_id: int, partial: bool) -> Response:
        serializer = IssueWriteSerializer(data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        try:
            logger.info(
                "Issue update request user_id=%s issue_id=%s partial=%s fields=%s",
                request.user.id,
                issue_id,
                partial,
                ",".join(sorted(serializer.validated_data.keys())),
            )
            self.issue_service.enforce_update_permission(
                issue_id=issue_id,
                actor_user_id=request.user.id,
                data=dict(serializer.validated_data),
            )
            issue = self.issue_service.update_issue(
                issue_id=issue_id,
                data=dict(serializer.validated_data),
            )
            logger.info("Issue update success user_id=%s issue_id=%s", request.user.id, issue_id)
            return Response(IssueReadSerializer(issue).data)
        except NotFoundError as exc:
            logger.warning("Issue update not found user_id=%s issue_id=%s", request.user.id, issue_id)
            return Response({"error": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        except ValidationError as exc:
            logger.warning("Issue update validation error user_id=%s issue_id=%s error=%s", request.user.id, issue_id, str(exc))
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except PermissionDeniedError as exc:
            logger.warning("Issue update forbidden user_id=%s issue_id=%s", request.user.id, issue_id)
            return Response({"error": str(exc)}, status=status.HTTP_403_FORBIDDEN)

