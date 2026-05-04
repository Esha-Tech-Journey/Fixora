"""
common/validators.py

Shared validation utilities used across multiple apps.
"""

from common.exceptions import ValidationError


def validate_not_blank(value: str, field_name: str) -> None:
    """
    Raise ValidationError if value is empty or whitespace-only.
    
    Args:
        value: The string to validate.
        field_name: Name of the field (for error message).
    
    Raises:
        ValidationError: If value is blank.
    """
    if not value or not value.strip():
        raise ValidationError(f"{field_name} cannot be blank.")