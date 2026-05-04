import pytest
from django.contrib.auth import get_user_model

from comments.repositories import CommentRepository
from issues.models import Issue


pytestmark = pytest.mark.django_db


@pytest.fixture
def user():
    return get_user_model().objects.create_user(
        username="alice", email="alice@example.com", password="Testpass1!"
    )


@pytest.fixture
def issue(user):
    return Issue.objects.create(
        title="Sample issue",
        description="Desc",
        reporter=user,
        assignee=user,
    )


@pytest.fixture
def comment_repository():
    return CommentRepository()


def test_create_and_get_by_id(comment_repository, issue, user):
    comment = comment_repository.create(issue=issue, author=user, text="First comment")

    fetched = comment_repository.get_by_id(comment.id)
    assert fetched is not None
    assert fetched.text == "First comment"
    assert fetched.issue_id == issue.id
    assert fetched.author_id == user.id


def test_get_by_issue_filters_correctly(comment_repository, issue, user):
    other_issue = Issue.objects.create(title="Other", description="d")
    comment_repository.create(issue=issue, author=user, text="C1")
    comment_repository.create(issue=other_issue, author=user, text="C2")

    comments = comment_repository.get_by_issue(issue.id)
    assert comments.count() == 1
    assert comments.first().text == "C1"


def test_list_by_issue_alias(comment_repository, issue, user):
    comment_repository.create(issue=issue, author=user, text="C1")
    comments = comment_repository.list_by_issue(issue.id)
    assert comments.count() == 1


def test_count_by_issue(comment_repository, issue, user):
    comment_repository.create(issue=issue, author=user, text="C1")
    comment_repository.create(issue=issue, author=user, text="C2")
    assert comment_repository.count_by_issue(issue.id) == 2


def test_get_last_by_user_issue_returns_latest(comment_repository, issue, user):
    comment_repository.create(issue=issue, author=user, text="Old")
    latest = comment_repository.create(issue=issue, author=user, text="New")

    fetched = comment_repository.get_last_by_user_issue(issue_id=issue.id, user_id=user.id)
    assert fetched.id == latest.id
    assert fetched.text == "New"
