"""
Unit tests for issues repositories.

These tests avoid the real database and exercise repository query-building
behaviour with mocked ORM objects.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from django.db.models import Q

from issues.models import Issue
from issues.repositories import IssueRepository


class RecordingQuerySet:
    """Minimal queryset double that records filter/get calls."""

    def __init__(self) -> None:
        self.filter_calls: list[tuple[tuple, dict]] = []
        self.get_kwargs: dict | None = None
        self.get_result = None
        self.get_exception: Exception | None = None

    def all(self) -> "RecordingQuerySet":
        return self

    def filter(self, *args, **kwargs) -> "RecordingQuerySet":
        self.filter_calls.append((args, kwargs))
        return self

    def get(self, **kwargs):
        self.get_kwargs = kwargs
        if self.get_exception is not None:
            raise self.get_exception
        return self.get_result


@pytest.fixture
def repo() -> IssueRepository:
    """Return a repository instance."""
    return IssueRepository()


@pytest.fixture
def issue_obj() -> SimpleNamespace:
    """Return a lightweight issue-like object."""
    issue = SimpleNamespace(id=11, title="Broken login", is_deleted=False)
    issue.save = MagicMock()
    issue.delete = MagicMock()
    return issue


class TestIssueRepository:
    """Test IssueRepository query-building and persistence behaviour."""

    def test_create_calls_model_manager_and_returns_issue(self, repo, monkeypatch, issue_obj):
        manager = MagicMock()
        manager.create.return_value = issue_obj
        monkeypatch.setattr(repo.model, "objects", manager)

        result = repo.create(title="Broken login", priority=Issue.Priority.HIGH)

        manager.create.assert_called_once_with(title="Broken login", priority=Issue.Priority.HIGH)
        assert result is issue_obj

    def test_get_by_id_filters_out_soft_deleted_by_default(self, repo, monkeypatch, issue_obj):
        queryset = RecordingQuerySet()
        queryset.get_result = issue_obj
        manager = MagicMock()
        manager.select_related.return_value = queryset
        monkeypatch.setattr(repo.model, "objects", manager)

        result = repo.get_by_id(11)

        assert result is issue_obj
        assert queryset.filter_calls == [((), {"is_deleted": False})]
        assert queryset.get_kwargs == {"pk": 11}

    def test_get_by_id_can_include_soft_deleted_rows(self, repo, monkeypatch, issue_obj):
        queryset = RecordingQuerySet()
        queryset.get_result = issue_obj
        manager = MagicMock()
        manager.select_related.return_value = queryset
        monkeypatch.setattr(repo.model, "objects", manager)

        result = repo.get_by_id(11, include_deleted=True)

        assert result is issue_obj
        assert queryset.filter_calls == []
        assert queryset.get_kwargs == {"pk": 11}

    def test_get_by_id_returns_none_when_issue_does_not_exist(self, repo, monkeypatch):
        queryset = RecordingQuerySet()
        queryset.get_exception = Issue.DoesNotExist()
        manager = MagicMock()
        manager.select_related.return_value = queryset
        monkeypatch.setattr(repo.model, "objects", manager)

        result = repo.get_by_id(404)

        assert result is None
        assert queryset.get_kwargs == {"pk": 404}

    def test_list_applies_combined_filters_and_search(self, repo, monkeypatch):
        queryset = RecordingQuerySet()
        manager = MagicMock()
        manager.select_related.return_value = queryset
        monkeypatch.setattr(repo.model, "objects", manager)

        result = repo.list(
            status=Issue.Status.IN_PROGRESS,
            priority=Issue.Priority.HIGH,
            assignee=7,
            reporter=9,
            q="urgent",
        )

        assert result is queryset
        assert queryset.filter_calls[0] == ((), {"is_deleted": False})
        assert queryset.filter_calls[1] == ((), {"status": Issue.Status.IN_PROGRESS})
        assert queryset.filter_calls[2] == ((), {"priority": Issue.Priority.HIGH})
        assert queryset.filter_calls[3] == ((), {"assignee_id": 7})
        assert queryset.filter_calls[4] == ((), {"reporter_id": 9})

        search_args, search_kwargs = queryset.filter_calls[5]
        assert search_kwargs == {}
        assert len(search_args) == 1
        search_q = search_args[0]
        assert isinstance(search_q, Q)
        assert search_q.connector == "OR"
        assert ("title__icontains", "urgent") in search_q.children
        assert ("description__icontains", "urgent") in search_q.children
        assert ("tags__overlap", ["urgent"]) in search_q.children

    def test_list_can_include_soft_deleted_and_return_empty_queryset(self, repo, monkeypatch):
        queryset = RecordingQuerySet()
        manager = MagicMock()
        manager.select_related.return_value = queryset
        monkeypatch.setattr(repo.model, "objects", manager)

        result = repo.list(include_deleted=True)

        assert result is queryset
        assert queryset.filter_calls == []

    def test_update_sets_fields_saves_and_returns_issue(self, repo, issue_obj):
        result = repo.update(issue_obj, title="Updated", status=Issue.Status.RESOLVED)

        assert result is issue_obj
        assert issue_obj.title == "Updated"
        assert issue_obj.status == Issue.Status.RESOLVED
        issue_obj.save.assert_called_once_with()

    def test_soft_delete_marks_issue_deleted_and_updates_fields(self, repo, issue_obj):
        repo.soft_delete(issue_obj)

        assert issue_obj.is_deleted is True
        issue_obj.save.assert_called_once_with(update_fields=["is_deleted", "updated_at"])

    def test_delete_calls_issue_delete(self, repo, issue_obj):
        repo.delete(issue_obj)

        issue_obj.delete.assert_called_once_with()
