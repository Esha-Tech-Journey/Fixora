


# """
# comments/tests/integration/test_api.py

# Integration tests for Comment API endpoints.
# Tests the full request/response cycle including authentication,
# validation, and database operations.
# """

# import pytest
# from rest_framework import status
# from rest_framework.test import APIClient

# from accounts.models import CustomUser
# from issues.models import Issue
# from comments.models import Comment


# @pytest.fixture
# def api_client():
#     """Return an unauthenticated API client."""
#     return APIClient()


# @pytest.fixture
# def create_user(db):
#     """Factory fixture to create users."""
#     def _create_user(username="testuser", email="test@example.com", password="TestPass123!"):
#         return CustomUser.objects.create_user(
#             username=username,
#             email=email,
#             password=password,
#         )
#     return _create_user


# @pytest.fixture
# def auth_client(api_client, create_user):
#     """Return an authenticated API client."""
#     user = create_user()
#     api_client.force_authenticate(user=user)
#     api_client.user = user
#     return api_client


# @pytest.fixture
# def create_issue(create_user):
#     """Factory fixture to create issues."""
#     def _create_issue(title="Test Issue", reporter=None):
#         if reporter is None:
#             reporter = create_user(username="reporter", email="reporter@example.com")
#         return Issue.objects.create(
#             title=title,
#             description="Test description",
#             reporter=reporter,
#             priority="MEDIUM",
#             status="TO_DO",
#         )
#     return _create_issue


# @pytest.fixture
# def create_comment(create_user, create_issue):
#     """Factory fixture to create comments."""
#     def _create_comment(text="Test comment", author=None, issue=None):
#         if author is None:
#             author = create_user(username="commenter", email="commenter@example.com")
#         if issue is None:
#             issue = create_issue()
#         return Comment.objects.create(
#             text=text,
#             author=author,
#             issue=issue,
#         )
#     return _create_comment


# # ============================================================================
# # TEST: LIST COMMENTS (GET /api/?issue_id=X)
# # ============================================================================

# @pytest.mark.django_db
# class TestListComments:
#     """Tests for GET /api/?issue_id=X endpoint."""

#     # NOTE: reverse('comment-list') resolves to "/api/" in this project
#     URL = "/api/comments/"

#     def test_list_comments_success(self, auth_client, create_issue):
#         """Should return list of comments for an issue."""
#         issue = create_issue()

#         # Create 2 comments on the issue
#         Comment.objects.create(text="First comment", author=auth_client.user, issue=issue)
#         Comment.objects.create(text="Second comment", author=auth_client.user, issue=issue)

#         response = auth_client.get(f"{self.URL}?issue_id={issue.id}")

#         assert response.status_code == status.HTTP_200_OK
#         assert len(response.data) == 2
#         assert response.data[0]["text"] == "First comment"
#         assert response.data[1]["text"] == "Second comment"

#     def test_list_comments_empty(self, auth_client, create_issue):
#         """Should return empty list if no comments on issue."""
#         issue = create_issue()

#         response = auth_client.get(f"{self.URL}?issue_id={issue.id}")

#         assert response.status_code == status.HTTP_200_OK
#         assert len(response.data) == 0

#     def test_list_comments_without_issue_id(self, auth_client):
#         """Should return 400 error if issue_id not provided."""
#         response = auth_client.get(self.URL)

#         assert response.status_code == status.HTTP_400_BAD_REQUEST

#     def test_list_comments_invalid_issue_id(self, auth_client):
#         """Should return 400 error if issue_id is not an integer."""
#         response = auth_client.get(f"{self.URL}?issue_id=abc")

#         assert response.status_code == status.HTTP_400_BAD_REQUEST

#     def test_list_comments_unauthenticated(self, api_client, create_issue):
#         """Should return 401 if not authenticated."""
#         issue = create_issue()

#         response = api_client.get(f"{self.URL}?issue_id={issue.id}")

#         assert response.status_code == status.HTTP_401_UNAUTHORIZED

#     def test_list_comments_includes_author_details(self, auth_client, create_issue):
#         """Should include nested author details in response."""
#         issue = create_issue()
#         Comment.objects.create(text="Test", author=auth_client.user, issue=issue)

#         response = auth_client.get(f"{self.URL}?issue_id={issue.id}")

#         assert response.status_code == status.HTTP_200_OK
#         assert "author" in response.data[0]
#         assert "username" in response.data[0]["author"]
#         assert "email" in response.data[0]["author"]

#     def test_list_comments_includes_issue_details(self, auth_client, create_issue):
#         """Should include nested issue details in response."""
#         issue = create_issue()
#         Comment.objects.create(text="Test", author=auth_client.user, issue=issue)

#         response = auth_client.get(f"{self.URL}?issue_id={issue.id}")

#         assert response.status_code == status.HTTP_200_OK
#         assert "issue" in response.data[0]
#         assert "id" in response.data[0]["issue"]
#         assert "title" in response.data[0]["issue"]


# # ============================================================================
# # TEST: CREATE COMMENT (POST /api/)
# # ============================================================================

# @pytest.mark.django_db
# class TestCreateComment:
#     """Tests for POST /api/ endpoint."""

#     # Same list/create URL
#     URL = "/api/comments/"

#     def test_create_comment_success(self, auth_client, create_issue):
#         """Should create comment with valid data."""
#         issue = create_issue()

#         payload = {
#             "issue_id": issue.id,
#             "text": "This is a test comment"
#         }

#         response = auth_client.post(self.URL, payload, format="json")

#         assert response.status_code == status.HTTP_201_CREATED
#         assert response.data["text"] == "This is a test comment"
#         assert response.data["author"]["username"] == auth_client.user.username
#         assert response.data["issue"]["id"] == issue.id

#         # Verify in database
#         assert Comment.objects.filter(text="This is a test comment").exists()

#     def test_create_comment_author_from_jwt(self, auth_client, create_issue):
#         """Author should be set from authenticated user, not request body."""
#         issue = create_issue()

#         payload = {
#             "issue_id": issue.id,
#             "text": "Test comment"
#         }

#         response = auth_client.post(self.URL, payload, format="json")

#         assert response.status_code == status.HTTP_201_CREATED
#         assert response.data["author"]["id"] == auth_client.user.id

#     def test_create_comment_invalid_issue_id(self, auth_client):
#         """Should return 400 if issue doesn't exist."""
#         payload = {
#             "issue_id": 99999,
#             "text": "This is a test comment"
#         }

#         response = auth_client.post(self.URL, payload, format="json")

#         assert response.status_code == status.HTTP_400_BAD_REQUEST

#     def test_create_comment_deleted_issue(self, auth_client, create_issue):
#         """Should return 400 if issue is soft-deleted."""
#         issue = create_issue()
#         issue.is_deleted = True
#         issue.save()

#         payload = {
#             "issue_id": issue.id,
#             "text": "This is a test comment"
#         }

#         response = auth_client.post(self.URL, payload, format="json")

#         assert response.status_code == status.HTTP_400_BAD_REQUEST

#     def test_create_comment_blank_text(self, auth_client, create_issue):
#         """Should return 400 if text is blank."""
#         issue = create_issue()

#         payload = {
#             "issue_id": issue.id,
#             "text": "   "
#         }

#         response = auth_client.post(self.URL, payload, format="json")

#         assert response.status_code == status.HTTP_400_BAD_REQUEST

#     def test_create_comment_missing_text(self, auth_client, create_issue):
#         """Should return 400 if text is missing."""
#         issue = create_issue()

#         payload = {
#             "issue_id": issue.id
#         }

#         response = auth_client.post(self.URL, payload, format="json")

#         assert response.status_code == status.HTTP_400_BAD_REQUEST

#     def test_create_comment_missing_issue_id(self, auth_client):
#         """Should return 400 if issue_id is missing."""
#         payload = {
#             "text": "This is a test comment"
#         }

#         response = auth_client.post(self.URL, payload, format="json")

#         assert response.status_code == status.HTTP_400_BAD_REQUEST

#     def test_create_comment_unauthenticated(self, api_client, create_issue):
#         """Should return 401 if not authenticated."""
#         issue = create_issue()

#         payload = {
#             "issue_id": issue.id,
#             "text": "This is a test comment"
#         }

#         response = api_client.post(self.URL, payload, format="json")

#         assert response.status_code == status.HTTP_401_UNAUTHORIZED


# # ============================================================================
# # TEST: RETRIEVE COMMENT (GET /api/{id}/)
# # ============================================================================

# @pytest.mark.django_db
# class TestRetrieveComment:
#     """Tests for GET /api/{id}/ endpoint."""

#     def test_retrieve_comment_success(self, auth_client, create_issue):
#         """Should return single comment by ID."""
#         issue = create_issue()
#         comment = Comment.objects.create(
#             text="Test comment",
#             author=auth_client.user,
#             issue=issue,
#         )

#         response = auth_client.get(f"/api/{comment.id}/")

#         assert response.status_code == status.HTTP_200_OK
#         assert response.data["id"] == comment.id
#         assert response.data["text"] == "Test comment"

#     def test_retrieve_comment_not_found(self, auth_client):
#         """Should return 404 if comment doesn't exist."""
#         response = auth_client.get("/api/99999/")

#         assert response.status_code == status.HTTP_404_NOT_FOUND

#     def test_retrieve_comment_unauthenticated(self, api_client, create_comment):
#         """Should return 401 if not authenticated."""
#         comment = create_comment()

#         response = api_client.get(f"/api/{comment.id}/")

#         assert response.status_code == status.HTTP_401_UNAUTHORIZED

#     def test_retrieve_comment_includes_nested_data(self, auth_client, create_issue):
#         """Should include nested author and issue details."""
#         issue = create_issue()
#         comment = Comment.objects.create(
#             text="Test comment",
#             author=auth_client.user,
#             issue=issue,
#         )

#         response = auth_client.get(f"/api/{comment.id}/")

#         assert response.status_code == status.HTTP_200_OK
#         assert "author" in response.data
#         assert "issue" in response.data
#         assert response.data["author"]["username"] == auth_client.user.username
#         assert response.data["issue"]["title"] == issue.title


# # ============================================================================
# # TEST: NO EDIT/DELETE ENDPOINTS
# # ============================================================================

# @pytest.mark.django_db
# class TestNoEditDelete:
#     """Verify that PUT, PATCH, DELETE are not allowed (comments are permanent)."""

#     def test_put_not_allowed(self, auth_client, create_issue):
#         """PUT should return 405 Method Not Allowed."""
#         issue = create_issue()
#         comment = Comment.objects.create(
#             text="Test comment",
#             author=auth_client.user,
#             issue=issue,
#         )

#         payload = {"text": "Updated text"}
#         response = auth_client.put(f"/api/{comment.id}/", payload, format="json")

#         assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

#     def test_patch_not_allowed(self, auth_client, create_issue):
#         """PATCH should return 405 Method Not Allowed."""
#         issue = create_issue()
#         comment = Comment.objects.create(
#             text="Test comment",
#             author=auth_client.user,
#             issue=issue,
#         )

#         payload = {"text": "Updated text"}
#         response = auth_client.patch(f"/api/{comment.id}/", payload, format="json")

#         assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

#     def test_delete_not_allowed(self, auth_client, create_issue):
#         """DELETE should return 405 Method Not Allowed."""
#         issue = create_issue()
#         comment = Comment.objects.create(
#             text="Test comment",
#             author=auth_client.user,
#             issue=issue,
#         )

#         response = auth_client.delete(f"/api/{comment.id}/")

#         assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED





"""
comments/tests/integration/test_api.py

Integration tests for Comment API endpoints.
Tests the full request/response cycle including authentication,
validation, and database operations.
"""

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from accounts.models import CustomUser
from issues.models import Issue
from comments.models import Comment


@pytest.fixture
def api_client():
    """Return an unauthenticated API client."""
    return APIClient()


@pytest.fixture
def create_user(db):
    """Factory fixture to create users."""
    def _create_user(username="testuser", email="test@example.com", password="TestPass123!"):
        return CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password,
        )
    return _create_user


@pytest.fixture
def auth_client(api_client, create_user):
    """Return an authenticated API client."""
    user = create_user()
    api_client.force_authenticate(user=user)
    api_client.user = user
    return api_client


@pytest.fixture
def create_issue(create_user):
    """Factory fixture to create issues."""
    def _create_issue(title="Test Issue", reporter=None):
        if reporter is None:
            reporter = create_user(username="reporter", email="reporter@example.com")
        return Issue.objects.create(
            title=title,
            description="Test description",
            reporter=reporter,
            priority="MEDIUM",
            status="TO_DO",
        )
    return _create_issue


@pytest.fixture
def create_comment(create_user, create_issue):
    """Factory fixture to create comments."""
    def _create_comment(text="Test comment", author=None, issue=None):
        if author is None:
            author = create_user(username="commenter", email="commenter@example.com")
        if issue is None:
            issue = create_issue()
        return Comment.objects.create(
            text=text,
            author=author,
            issue=issue,
        )
    return _create_comment


# ============================================================================
# TEST: LIST COMMENTS (GET /api/comments/?issue_id=X)
# ============================================================================

@pytest.mark.django_db
class TestListComments:
    """Tests for GET /api/comments/?issue_id=X endpoint."""

    URL = "/api/comments/"

    def test_list_comments_success(self, auth_client, create_issue):
        """Should return list of comments for an issue."""
        issue = create_issue()

        # Create 2 comments on the issue
        Comment.objects.create(text="First comment", author=auth_client.user, issue=issue)
        Comment.objects.create(text="Second comment", author=auth_client.user, issue=issue)

        response = auth_client.get(f"{self.URL}?issue_id={issue.id}")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
        assert response.data[0]["text"] == "First comment"
        assert response.data[1]["text"] == "Second comment"

    def test_list_comments_empty(self, auth_client, create_issue):
        """Should return empty list if no comments on issue."""
        issue = create_issue()

        response = auth_client.get(f"{self.URL}?issue_id={issue.id}")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 0

    def test_list_comments_without_issue_id(self, auth_client):
        """Should return 400 error if issue_id not provided."""
        response = auth_client.get(self.URL)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_list_comments_invalid_issue_id(self, auth_client):
        """Should return 400 error if issue_id is not an integer."""
        response = auth_client.get(f"{self.URL}?issue_id=abc")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_list_comments_unauthenticated(self, api_client, create_issue):
        """Should return 401 if not authenticated."""
        issue = create_issue()

        response = api_client.get(f"{self.URL}?issue_id={issue.id}")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_comments_includes_author_details(self, auth_client, create_issue):
        """Should include nested author details in response."""
        issue = create_issue()
        Comment.objects.create(text="Test", author=auth_client.user, issue=issue)

        response = auth_client.get(f"{self.URL}?issue_id={issue.id}")

        assert response.status_code == status.HTTP_200_OK
        assert "author" in response.data[0]
        assert "username" in response.data[0]["author"]
        assert "email" in response.data[0]["author"]

    def test_list_comments_includes_issue_details(self, auth_client, create_issue):
        """Should include nested issue details in response."""
        issue = create_issue()
        Comment.objects.create(text="Test", author=auth_client.user, issue=issue)

        response = auth_client.get(f"{self.URL}?issue_id={issue.id}")

        assert response.status_code == status.HTTP_200_OK
        assert "issue" in response.data[0]
        assert "id" in response.data[0]["issue"]
        assert "title" in response.data[0]["issue"]


# ============================================================================
# TEST: CREATE COMMENT (POST /api/comments/)
# ============================================================================

@pytest.mark.django_db
class TestCreateComment:
    """Tests for POST /api/comments/ endpoint."""

    URL = "/api/comments/"

    def test_create_comment_success(self, auth_client, create_issue):
        """Should create comment with valid data."""
        issue = create_issue()

        payload = {
            "issue_id": issue.id,
            "text": "This is a test comment"
        }

        response = auth_client.post(self.URL, payload, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["text"] == "This is a test comment"
        assert response.data["author"]["username"] == auth_client.user.username
        assert response.data["issue"]["id"] == issue.id

        # Verify in database
        assert Comment.objects.filter(text="This is a test comment").exists()

    def test_create_comment_author_from_jwt(self, auth_client, create_issue):
        """Author should be set from authenticated user, not request body."""
        issue = create_issue()

        payload = {
            "issue_id": issue.id,
            "text": "Test comment"
        }

        response = auth_client.post(self.URL, payload, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["author"]["id"] == auth_client.user.id

    def test_create_comment_invalid_issue_id(self, auth_client):
        """Should return 400 if issue doesn't exist."""
        payload = {
            "issue_id": 99999,
            "text": "This is a test comment"
        }

        response = auth_client.post(self.URL, payload, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_comment_deleted_issue(self, auth_client, create_issue):
        """Should return 400 if issue is soft-deleted."""
        issue = create_issue()
        issue.is_deleted = True
        issue.save()

        payload = {
            "issue_id": issue.id,
            "text": "This is a test comment"
        }

        response = auth_client.post(self.URL, payload, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_comment_blank_text(self, auth_client, create_issue):
        """Should return 400 if text is blank."""
        issue = create_issue()

        payload = {
            "issue_id": issue.id,
            "text": "   "
        }

        response = auth_client.post(self.URL, payload, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_comment_missing_text(self, auth_client, create_issue):
        """Should return 400 if text is missing."""
        issue = create_issue()

        payload = {
            "issue_id": issue.id
        }

        response = auth_client.post(self.URL, payload, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_comment_missing_issue_id(self, auth_client):
        """Should return 400 if issue_id is missing."""
        payload = {
            "text": "This is a test comment"
        }

        response = auth_client.post(self.URL, payload, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_comment_unauthenticated(self, api_client, create_issue):
        """Should return 401 if not authenticated."""
        issue = create_issue()

        payload = {
            "issue_id": issue.id,
            "text": "This is a test comment"
        }

        response = api_client.post(self.URL, payload, format="json")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# ============================================================================
# TEST: RETRIEVE COMMENT (GET /api/comments/{id}/)
# ============================================================================

@pytest.mark.django_db
class TestRetrieveComment:
    """Tests for GET /api/comments/{id}/ endpoint."""

    URL = "/api/comments/"

    def test_retrieve_comment_success(self, auth_client, create_issue):
        """Should return single comment by ID."""
        issue = create_issue()
        comment = Comment.objects.create(
            text="Test comment",
            author=auth_client.user,
            issue=issue,
        )

        response = auth_client.get(f"{self.URL}{comment.id}/")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["id"] == comment.id
        assert response.data["text"] == "Test comment"

    def test_retrieve_comment_not_found(self, auth_client):
        """Should return 404 if comment doesn't exist."""
        response = auth_client.get(f"{self.URL}99999/")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_retrieve_comment_unauthenticated(self, api_client, create_comment):
        """Should return 401 if not authenticated."""
        comment = create_comment()

        response = api_client.get(f"{self.URL}{comment.id}/")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_retrieve_comment_includes_nested_data(self, auth_client, create_issue):
        """Should include nested author and issue details."""
        issue = create_issue()
        comment = Comment.objects.create(
            text="Test comment",
            author=auth_client.user,
            issue=issue,
        )

        response = auth_client.get(f"{self.URL}{comment.id}/")

        assert response.status_code == status.HTTP_200_OK
        assert "author" in response.data
        assert "issue" in response.data
        assert response.data["author"]["username"] == auth_client.user.username
        assert response.data["issue"]["title"] == issue.title


# ============================================================================
# TEST: NO EDIT/DELETE ENDPOINTS
# ============================================================================

@pytest.mark.django_db
class TestNoEditDelete:
    """Verify that PUT, PATCH, DELETE are not allowed (comments are permanent)."""

    URL = "/api/comments/"

    def test_put_not_allowed(self, auth_client, create_issue):
        """PUT should return 405 Method Not Allowed."""
        issue = create_issue()
        comment = Comment.objects.create(
            text="Test comment",
            author=auth_client.user,
            issue=issue,
        )

        payload = {"text": "Updated text"}
        response = auth_client.put(f"{self.URL}{comment.id}/", payload, format="json")

        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    def test_patch_not_allowed(self, auth_client, create_issue):
        """PATCH should return 405 Method Not Allowed."""
        issue = create_issue()
        comment = Comment.objects.create(
            text="Test comment",
            author=auth_client.user,
            issue=issue,
        )

        payload = {"text": "Updated text"}
        response = auth_client.patch(f"{self.URL}{comment.id}/", payload, format="json")

        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    def test_delete_not_allowed(self, auth_client, create_issue):
        """DELETE should return 405 Method Not Allowed."""
        issue = create_issue()
        comment = Comment.objects.create(
            text="Test comment",
            author=auth_client.user,
            issue=issue,
        )

        response = auth_client.delete(f"{self.URL}{comment.id}/")

        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED 
        
        
        
        
        
        
        