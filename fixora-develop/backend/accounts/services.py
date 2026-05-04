"""
accounts/services.py

Service layer for user-related business logic.
Orchestrates repositories and validators.
"""

import logging
from typing import Any

from django.db.models import QuerySet

from accounts.models import CustomUser
from accounts.repositories import UserRepository
from accounts.validators import RegistrationValidator
from common.exceptions import NotFoundError, ValidationError

logger = logging.getLogger(__name__)


class AuthService:
    """
    Handles registration and authentication business logic.
    """

    def __init__(self) -> None:
        self.repository = UserRepository()
        self.validator = RegistrationValidator()

    def register(self, data: dict[str, Any]) -> CustomUser:
        """
        Register a new user.
        
        Flow:
        1. Validate password rules
        2. Check username/email uniqueness
        3. Create user with hashed password
        
        Args:
            data: Validated registration data from serializer.
        
        Returns:
            Newly created CustomUser instance.
        
        Raises:
            ValidationError: If validation fails.
        """
        # Step 1 — Validate passwords
        self.validator.validate(data)

        # Step 2 — Check uniqueness
        if self.repository.exists_by_username(data["username"]):
            raise ValidationError("Username already exists.")

        if self.repository.exists_by_email(data["email"]):
            raise ValidationError("Email already exists.")

        # Step 3 — Create user
        user = self.repository.create_user(
            username=data["username"],
            email=data["email"],
            password=data["password"],
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
        )

        logger.info("User registered successfully: %s", user.username)
        return user


class UserService:
    """
    Handles user query business logic.
    """

    def __init__(self) -> None:
        self.repository = UserRepository()

    def get_all_users(self) -> QuerySet:
        """Return all active users."""
        return self.repository.get_all_active()

    def get_user_by_id(self, user_id: int) -> CustomUser:
        """
        Get user by ID.
        
        Args:
            user_id: The user's primary key.
        
        Returns:
            CustomUser instance.
        
        Raises:
            NotFoundError: If user doesn't exist.
        """
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"User with id={user_id} not found.")
        return user