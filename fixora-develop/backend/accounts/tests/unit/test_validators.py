"""
Unit tests for accounts validators.

Tests password validation logic in isolation.
"""

import pytest

from accounts.validators import RegistrationValidator
from common.exceptions import ValidationError


# ============================================================================
# Test Data Builders (DRY Principle)
# ============================================================================

class PasswordDataBuilder:
    """Builder for creating password test data."""
    
    def __init__(self, password="StrongPass123!", confirm=None):
        self.password = password
        self.confirm = confirm if confirm is not None else password
    
    def with_password(self, password):
        self.password = password
        self.confirm = password
        return self
    
    def with_mismatch(self):
        self.confirm = "DifferentPass123!"
        return self
    
    def build(self):
        return {
            "password": self.password,
            "password_confirm": self.confirm
        }


class TestPasswordDataBuilder:
    """Unit tests for PasswordDataBuilder helper methods."""

    def test_with_password_sets_password_and_confirm(self):
        """Test with_password updates both password and confirm values."""
        data = PasswordDataBuilder().with_password("NewStrong123!").build()

        assert data["password"] == "NewStrong123!"
        assert data["password_confirm"] == "NewStrong123!"


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def validator():
    """Return a RegistrationValidator instance."""
    return RegistrationValidator()


@pytest.fixture
def password_builder():
    """Return a PasswordDataBuilder instance."""
    return PasswordDataBuilder()


# ============================================================================
# Tests
# ============================================================================

class TestRegistrationValidator:
    """Test suite for RegistrationValidator."""

    def test_validate_accepts_strong_password(self, validator, password_builder):
        """Test that validator accepts a strong password with matching confirm."""
        data = password_builder.build()
        
        validator.validate(data)

    def test_validate_password_mismatch(self, validator, password_builder):
        """Test that validator raises error when passwords don't match."""
        data = password_builder.with_mismatch().build()
        
        with pytest.raises(ValidationError) as exc_info:
            validator.validate(data)
        
        assert "do not match" in str(exc_info.value).lower()

    @pytest.mark.parametrize("password,expected_error", [
        ("Short1!", "8 characters"),
        ("lowercase123!", "uppercase"),
        ("UPPERCASE123!", "lowercase"),
        ("PasswordOnly!", "digit"),
        ("Password123", "special character"),
        ("", "8 characters"),
    ])
    def test_validate_weak_passwords(self, validator, password, expected_error):
        """Test that validator raises errors for various weak passwords."""
        data = {
            "password": password,
            "password_confirm": password
        }
        
        with pytest.raises(ValidationError) as exc_info:
            validator.validate(data)
        
        assert expected_error in str(exc_info.value).lower()

    def test_validate_password_exactly_8_chars(self, validator):
        """Test that validator accepts password with exactly 8 characters (boundary)."""
        data = {
            "password": "Pass123!",
            "password_confirm": "Pass123!"
        }
        
        validator.validate(data)

    @pytest.mark.parametrize("special_char", ["!", "@", "#", "$", "%", "^", "&", "*", "(", ")", "?"])
    def test_validate_with_various_special_characters(self, validator, special_char):
        """Test that validator accepts various special characters."""
        password = f"Password123{special_char}"
        data = {
            "password": password,
            "password_confirm": password
        }
        
        validator.validate(data)
