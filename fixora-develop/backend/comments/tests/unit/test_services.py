import pytest
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.utils import timezone

from comments.services import CommentService
from common.exceptions import NotFoundError, ValidationError
from issues.models import Issue


pytestmark = pytest.mark.django_db


@pytest.fixture
def user():
    return get_user_model().objects.create_user(
        username="bob", email="bob@example.com", password="Testpass1!"
    )


@pytest.fixture
def issue(user):
    return Issue.objects.create(
        title="Issue for comments",
        description="Desc",
        reporter=user,
    )


@pytest.fixture
def service():
    return CommentService()


def test_create_comment_success(service, issue, user):
    comment = service.create_comment(issue_id=issue.id, author=user, text="Hello")
    assert comment.text == "Hello"
    assert comment.issue_id == issue.id
    assert comment.author_id == user.id


def test_create_comment_issue_not_found_raises(service, user):
    with pytest.raises(NotFoundError):
        service.create_comment(issue_id=999, author=user, text="Oops")


def test_create_comment_deleted_issue_raises(service, issue, user):
    issue.is_deleted = True
    issue.save(update_fields=["is_deleted"])

    with pytest.raises(ValidationError):
        service.create_comment(issue_id=issue.id, author=user, text="Nope")


def test_get_comments_by_issue_returns_queryset(service, issue, user):
    service.create_comment(issue_id=issue.id, author=user, text="Hi")
    comments = service.get_comments_by_issue(issue.id)
    assert comments.count() == 1
    assert comments.first().text == "Hi"


def test_get_comment_by_id_returns_comment(service, issue, user):
    comment = service.create_comment(issue_id=issue.id, author=user, text="Detail")
    fetched = service.get_comment_by_id(comment.id)
    assert fetched.id == comment.id
    assert fetched.text == "Detail"


def test_get_comment_by_id_missing_raises(service):
    with pytest.raises(NotFoundError):
        service.get_comment_by_id(12345)


def test_duplicate_comment_within_cooldown_raises(service, issue, user):
    service.create_comment(issue_id=issue.id, author=user, text="Repeat me")

    with pytest.raises(ValidationError):
        service.create_comment(issue_id=issue.id, author=user, text="Repeat me")


def test_duplicate_comment_after_cooldown_allowed(service, issue, user):
    first = service.create_comment(issue_id=issue.id, author=user, text="Repeat me")
    # Move first comment outside the 5-minute window
    first.created_at = timezone.now() - timedelta(minutes=6)
    first.save(update_fields=["created_at"])

    second = service.create_comment(issue_id=issue.id, author=user, text="Repeat me")
    assert second.id != first.id
