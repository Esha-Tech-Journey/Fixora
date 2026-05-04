"""
Unit tests for issue validators and filter serializers.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import pytest

from common.exceptions import ValidationError
from issues.models import Issue
from issues.serializers import IssueFilterSerializer, IssueWriteSerializer
from issues.validators import IssueValidator


@pytest.fixture
def validator() -> IssueValidator:
    """Return an IssueValidator instance."""
    return IssueValidator()


class TestIssueValidator:
    """Test service-layer validation rules for issues."""

    def test_validate_create_accepts_valid_payload(self, validator):
        payload = {
            "title": "Broken login",
            "description": "Users cannot sign in",
            "priority": Issue.Priority.HIGH,
            "status": Issue.Status.TO_DO,
            "tags": ["bug", "backend"],
            "assignee_id": 3,
            "due_date": date(2026, 3, 20),
        }

        validator.validate_create(payload)

    @pytest.mark.parametrize(
        "payload",
        [
            {},
            {"title": "   "},
            {"title": "x" * 201},
            {"title": "Bug", "description": "x" * 1001},
            {"title": "Bug", "priority": "INVALID"},
            {"title": "Bug", "status": "INVALID"},
            {"title": "Bug", "tags": "bug"},
            {"title": "Bug", "tags": ["", "ok"]},
            {"title": "Bug", "tags": ["x" * 101]},
            {"title": "Bug", "due_date": "tomorrow"},
            {"title": "Bug", "reporter": SimpleNamespace(pk=1), "reporter_id": 1},
            {"title": "Bug", "unexpected": "value"},
        ],
    )
    def test_validate_create_rejects_invalid_payloads(self, validator, payload):
        with pytest.raises(ValidationError):
            validator.validate_create(payload)

    def test_validate_update_accepts_partial_payload(self, validator):
        validator.validate_update({"status": Issue.Status.IN_PROGRESS})

    @pytest.mark.parametrize(
        "payload",
        [
            {},
            {"priority": "BAD"},
            {"status": "BAD"},
            {"assignee": SimpleNamespace(pk=1), "assignee_id": 1},
            {"unknown": "field"},
        ],
    )
    def test_validate_update_rejects_invalid_payloads(self, validator, payload):
        with pytest.raises(ValidationError):
            validator.validate_update(payload)

    def test_validate_list_filters_accepts_valid_combination(self, validator):
        validator.validate_list_filters(
            status=Issue.Status.RESOLVED,
            priority=Issue.Priority.LOW,
            assignee=2,
            reporter=4,
            q="login",
        )

    @pytest.mark.parametrize(
        "kwargs",
        [
            {"status": "BAD"},
            {"priority": "BAD"},
            {"assignee": 0},
            {"reporter": "bad"},
            {"q": "   "},
        ],
    )
    def test_validate_list_filters_rejects_invalid_values(self, validator, kwargs):
        with pytest.raises(ValidationError):
            validator.validate_list_filters(**kwargs)

    def test_validate_issue_id_requires_positive_integer(self, validator):
        validator.validate_issue_id(1)

        with pytest.raises(ValidationError):
            validator.validate_issue_id(0)

    def test_validate_due_date_accepts_none_or_date(self, validator):
        validator.validate_due_date(None)
        validator.validate_due_date(date(2026, 4, 1))

        with pytest.raises(ValidationError):
            validator.validate_due_date("2026-04-01")

    def test_validate_tags_requires_non_blank_list_of_strings(self, validator):
        validator.validate_tags(["bug", "backend"])
        validator.validate_tags([])

        with pytest.raises(ValidationError):
            validator.validate_tags(["bug", " "])

    def test_validate_search_query_requires_non_blank_string(self, validator):
        validator.validate_search_query("login")

        with pytest.raises(ValidationError):
            validator.validate_search_query(" ")


class TestIssueFilterSerializer:
    """Test API-level filter query-param validation."""

    def test_issue_filter_serializer_accepts_valid_combined_filters(self):
        serializer = IssueFilterSerializer(
            data={
                "status": Issue.Status.TO_DO,
                "priority": Issue.Priority.HIGH,
                "assignee": 7,
                "q": "login",
            }
        )

        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["status"] == Issue.Status.TO_DO
        assert serializer.validated_data["priority"] == Issue.Priority.HIGH
        assert serializer.validated_data["assignee"] == 7
        assert serializer.validated_data["q"] == "login"

    @pytest.mark.parametrize(
        "query_params",
        [
            {"status": "INVALID"},
            {"priority": "INVALID"},
            {"assignee": 0},
            {"q": ""},
            {"q": "x" * 201},
        ],
    )
    def test_issue_filter_serializer_rejects_invalid_params(self, query_params):
        serializer = IssueFilterSerializer(data=query_params)

        assert serializer.is_valid() is False

    def test_issue_filter_serializer_allows_empty_filters(self):
        serializer = IssueFilterSerializer(data={})

        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data == {}


class TestIssueWriteSerializer:
    """Test small write-serializer normalization behaviour."""

    def test_validate_tags_trims_tags_and_discards_blank_values(self):
        serializer = IssueWriteSerializer()

        result = serializer.validate_tags([" bug ", "", " backend ", "   "])

        assert result == ["bug", "backend"]
