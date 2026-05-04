"""
Unit tests for accounts services.

Tests service layer business logic with mocked dependencies.
"""

import pytest
from unittest.mock import Mock, MagicMock

from accounts.services import AuthService, UserService
from accounts.repositories import UserRepository
from accounts.validators import RegistrationValidator
from common.exceptions import NotFoundError, ValidationError


# ============================================================================
# Test Data Builders
# ============================================================================

class RegistrationDataBuilder:
    """Builder for creating registration test data (DRY principle)."""
    
    def __init__(self):
        self._data = {
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "StrongPass123!",
            "password_confirm": "StrongPass123!",
            "first_name": "",
            "last_name": ""
        }
    
    def with_username(self, username):
        self._data["username"] = username
        return self
    
    def with_email(self, email):
        self._data["email"] = email
        return self
    
    def with_names(self, first_name, last_name):
        self._data["first_name"] = first_name
        self._data["last_name"] = last_name
        return self
    
    def build(self):
        return self._data.copy()


class TestRegistrationDataBuilder:
    """Unit tests for RegistrationDataBuilder helper methods."""

    def test_with_email_updates_email(self):
        """Test with_email updates the email field."""
        data = RegistrationDataBuilder().with_email("updated@example.com").build()

        assert data["email"] == "updated@example.com"

    def test_with_names_updates_first_and_last_name(self):
        """Test with_names updates first_name and last_name fields."""
        data = RegistrationDataBuilder().with_names("John", "Doe").build()

        assert data["first_name"] == "John"
        assert data["last_name"] == "Doe"


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def registration_data():
    """Return a RegistrationDataBuilder instance."""
    return RegistrationDataBuilder()


@pytest.fixture
def mock_user():
    """Create a mock user object with common attributes."""
    user = MagicMock()
    user.id = 1
    user.username = "mockuser"
    user.email = "mock@example.com"
    return user


# ============================================================================
# Tests
# ============================================================================

class TestAuthService:
    """Test suite for AuthService."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures (runs before each test)."""
        self.service = AuthService()
        self.service.repository = Mock(spec=UserRepository)
        self.service.validator = Mock(spec=RegistrationValidator)

    def test_register_success(self, registration_data, mock_user):
        """Test successful user registration."""
        data = registration_data.with_username("newuser").with_names("New", "User").build()
        
        # Setup mocks
        self.service.validator.validate.return_value = None
        self.service.repository.exists_by_username.return_value = False
        self.service.repository.exists_by_email.return_value = False
        mock_user.username = "newuser"
        self.service.repository.create_user.return_value = mock_user
        
        # Act
        result = self.service.register(data)
        
        # Assert
        self.service.validator.validate.assert_called_once_with(data)
        self.service.repository.exists_by_username.assert_called_once_with("newuser")
        self.service.repository.exists_by_email.assert_called_once()
        self.service.repository.create_user.assert_called_once()
        assert result.username == "newuser"

    @pytest.mark.parametrize("duplicate_field,exists_method,error_msg", [
        ("username", "exists_by_username", "username already exists"),
        ("email", "exists_by_email", "email already exists"),
    ])
    def test_register_duplicate_field(self, registration_data, duplicate_field, exists_method, error_msg):
        """Test registration with duplicate username or email raises ValidationError."""
        data = registration_data.build()
        
        # Setup mocks
        self.service.validator.validate.return_value = None
        self.service.repository.exists_by_username.return_value = (duplicate_field == "username")
        self.service.repository.exists_by_email.return_value = (duplicate_field == "email")
        
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            self.service.register(data)
        
        assert error_msg in str(exc_info.value).lower()
        self.service.repository.create_user.assert_not_called()

    @pytest.mark.parametrize("error_type,error_msg", [
        ("weak_password", "Password too weak"),
        ("password_mismatch", "Passwords do not match"),
    ])
    def test_register_validator_errors(self, registration_data, error_type, error_msg):
        """Test registration propagates validator errors."""
        data = registration_data.build()
        
        # Mock validator to raise error
        self.service.validator.validate.side_effect = ValidationError(error_msg)
        
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            self.service.register(data)
        
        assert error_msg.lower() in str(exc_info.value).lower()
        self.service.repository.exists_by_username.assert_not_called()

    def test_register_without_optional_fields(self, registration_data, mock_user):
        """Test registration with only required fields."""
        data = registration_data.with_username("minimaluser").build()
        
        # Setup mocks
        self.service.validator.validate.return_value = None
        self.service.repository.exists_by_username.return_value = False
        self.service.repository.exists_by_email.return_value = False
        mock_user.username = "minimaluser"
        self.service.repository.create_user.return_value = mock_user
        
        # Act
        self.service.register(data)
        
        # Assert - should pass empty strings for optional fields
        call_kwargs = self.service.repository.create_user.call_args.kwargs
        assert call_kwargs["first_name"] == ""
        assert call_kwargs["last_name"] == ""


class TestUserService:
    """Test suite for UserService."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures (runs before each test)."""
        self.service = UserService()
        self.service.repository = Mock(spec=UserRepository)

    def test_get_all_users_returns_active_only(self):
        """Test that get_all_users returns only active users from repository."""
        mock_queryset = MagicMock()
        self.service.repository.get_all_active.return_value = mock_queryset
        
        result = self.service.get_all_users()
        
        self.service.repository.get_all_active.assert_called_once()
        assert result == mock_queryset

    def test_get_user_by_id_found(self, mock_user):
        """Test get_user_by_id returns user when found."""
        self.service.repository.get_by_id.return_value = mock_user
        
        result = self.service.get_user_by_id(1)
        
        self.service.repository.get_by_id.assert_called_once_with(1)
        assert result.id == mock_user.id

    def test_get_user_by_id_not_found(self):
        """Test get_user_by_id raises NotFoundError when user doesn't exist."""
        self.service.repository.get_by_id.return_value = None
        
        with pytest.raises(NotFoundError) as exc_info:
            self.service.get_user_by_id(999)
        
        assert "999" in str(exc_info.value)
        assert "not found" in str(exc_info.value).lower()

    @pytest.mark.parametrize("user_id", [1, 42, 100])
    def test_get_user_by_id_with_different_ids(self, user_id):
        """Test get_user_by_id with different user IDs."""
        mock_user = MagicMock()
        mock_user.id = user_id
        self.service.repository.get_by_id.return_value = mock_user
        
        result = self.service.get_user_by_id(user_id)
        
        assert result.id == user_id
