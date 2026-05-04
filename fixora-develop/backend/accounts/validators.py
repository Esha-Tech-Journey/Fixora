"""
accounts/validators.py

Business-rule validators for user registration and authentication.
"""

import re

from common.exceptions import ValidationError


class RegistrationValidator:
    """
    Validates user registration data.
    
    Checks:
    - Passwords match
    - Password strength (length, uppercase, lowercase, digit, special char)
    """
    def validate(self, data: dict) -> None:
        """
        Run all registration validations.
        
        Args:
            data: Dictionary with 'password' and 'password_confirm' keys.
        
        Raises:
            ValidationError: If any validation fails.
        """
        self._validate_passwords_match(data)
        self._validate_password_strength(data["password"])

    def _validate_passwords_match(self, data: dict) -> None:
        """Raise ValidationError if passwords don't match."""
        if data.get("password") != data.get("password_confirm"):
            raise ValidationError("Passwords do not match.")

    def _validate_password_strength(self, password: str) -> None:
        """
        Validate password meets strength requirements.
        
        Rules:
        - At least 8 characters
        - At least 1 uppercase letter
        - At least 1 lowercase letter
        - At least 1 digit
        - At least 1 special character
        """
        if len(password) < 8:
            raise ValidationError(
                "Password must be at least 8 characters long."
            )

        if not re.search(r"[A-Z]", password):
            raise ValidationError(
                "Password must contain at least one uppercase letter."
            )

        if not re.search(r"[a-z]", password):
            raise ValidationError(
                "Password must contain at least one lowercase letter."
            )

        if not re.search(r"\d", password):
            raise ValidationError(
                "Password must contain at least one digit."
            )

        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            raise ValidationError(
                "Password must contain at least one special character."
            )
        