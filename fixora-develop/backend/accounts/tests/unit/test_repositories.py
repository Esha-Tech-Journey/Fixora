"""
Unit tests for accounts repositories.

Tests UserRepository database operations.
"""

import pytest
from django.contrib.auth import get_user_model
from django.db.models import QuerySet

from accounts.repositories import UserRepository

User = get_user_model()


# ============================================================================
# Constants
# ============================================================================

DEFAULT_PASSWORD = "TestPass123!"


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def repo():
    """Return a UserRepository instance."""
    return UserRepository()


@pytest.fixture
def user_factory(repo):
    """Factory fixture for creating test users with sensible defaults."""
    created_users = []
    
    def _create(username=None, email=None, password=DEFAULT_PASSWORD, **kwargs):
        # Auto-generate username/email if not provided
        if username is None:
            username = f"user_{len(created_users) + 1}"
        if email is None:
            email = f"{username}@example.com"
        
        user = repo.create_user(
            username=username,
            email=email,
            password=password,
            **kwargs
        )
        created_users.append(user)
        return user
    
    return _create


# ============================================================================
# Tests
# ============================================================================

@pytest.mark.django_db
class TestUserRepository:
    """Test suite for UserRepository."""

    def test_create_user_success(self, repo):
        """Test that create_user creates user with hashed password."""
        user = repo.create_user(
            username="testuser",
            email="test@example.com",
            password=DEFAULT_PASSWORD,
            first_name="Test",
            last_name="User"
        )
        
        assert user.id is not None
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.first_name == "Test"
        assert user.last_name == "User"
        assert user.password != DEFAULT_PASSWORD  # Password is hashed
        assert user.check_password(DEFAULT_PASSWORD)

    def test_create_user_without_names(self, repo):
        """Test that create_user works with only required fields."""
        user = repo.create_user(
            username="minimaluser",
            email="minimal@example.com",
            password=DEFAULT_PASSWORD
        )
        
        assert user.id is not None
        assert user.username == "minimaluser"
        assert user.first_name == ""
        assert user.last_name == ""

    @pytest.mark.parametrize("lookup_method,lookup_field,lookup_value", [
        ("get_by_id", "id", None),  # id will be set dynamically
        ("get_by_username", "username", "findme"),
        ("get_by_email", "email", "findme@example.com"),
    ])
    def test_get_by_field_existing_user(self, repo, user_factory, lookup_method, lookup_field, lookup_value):
        """Test that get_by_* methods return user when they exist."""
        user = user_factory(username="findme", email="findme@example.com")
        
        # For ID lookup, use the actual user ID
        if lookup_field == "id":
            lookup_value = user.id
        
        # Call the appropriate repository method
        found_user = getattr(repo, lookup_method)(lookup_value)
        
        assert found_user is not None
        assert found_user.id == user.id

    @pytest.mark.parametrize("lookup_method,lookup_value", [
        ("get_by_id", 99999),
        ("get_by_username", "nonexistent"),
        ("get_by_email", "nonexistent@example.com"),
    ])
    def test_get_by_field_nonexistent_user(self, repo, lookup_method, lookup_value):
        """Test that get_by_* methods return None when user doesn't exist."""
        result = getattr(repo, lookup_method)(lookup_value)
        
        assert result is None


    def test_get_all_active_includes_active_users(self, repo, user_factory):
        """Test that get_all_active returns only active users."""
        active1 = user_factory(username="active1", is_active=True)
        active2 = user_factory(username="active2", is_active=True)
        
        # Create inactive user
        inactive = user_factory(username="inactive", is_active=True)
        inactive.is_active = False
        inactive.save()
        
        active_users = repo.get_all_active()
        
        assert active_users.count() == 2
        active_ids = [u.id for u in active_users]
        assert active1.id in active_ids
        assert active2.id in active_ids
        assert inactive.id not in active_ids

    def test_get_all_active_returns_queryset(self, repo):
        """Test that get_all_active returns a QuerySet."""
        result = repo.get_all_active()
        
        assert isinstance(result, QuerySet)

    @pytest.mark.parametrize("method_name,field,value,expected", [
        ("exists_by_username", "username", "existinguser", True),
        ("exists_by_username", "username", "nonexistent", False),
        ("exists_by_email", "email", "existing@example.com", True),
        ("exists_by_email", "email", "nonexistent@example.com", False),
    ])
    def test_exists_by_field(self, repo, user_factory, method_name, field, value, expected):
        """Test that exists_by_* methods return correct boolean values."""
        # Create a user if we expect it to exist
        if expected:
            user_factory(username="existinguser", email="existing@example.com")
        
        # Call the method
        result = getattr(repo, method_name)(value)
        
        assert result is expected

    def test_exists_by_username_case_sensitive(self, repo, user_factory):
        """Test that exists_by_username is case-sensitive."""
        user_factory(username="CaseSensitive", email="case@example.com")
        
        assert repo.exists_by_username("CaseSensitive") is True
        assert repo.exists_by_username("casesensitive") is False

    def test_user_factory_autogenerates_username_and_email(self, user_factory):
        """Test user_factory auto-generates unique username/email defaults."""
        user1 = user_factory()
        user2 = user_factory()

        assert user1.username.startswith("user_")
        assert user1.email.endswith("@example.com")
        assert user2.username.startswith("user_")
        assert user1.username != user2.username
        assert user1.email != user2.email
