"""
accounts/repositories.py

Repository layer for user database operations.
Handles all direct database queries for CustomUser model.
"""

import logging
from typing import Optional

from django.db.models import QuerySet

from accounts.models import CustomUser

logger = logging.getLogger(__name__)

class UserRepository:
    """
    Repository for CustomUser database operations.
    
    Provides methods for creating, retrieving, and querying users.
    All database access for users should go through this class.
    """

    def __init__(self) -> None:
        self.model = CustomUser

    def get_by_id(self, user_id: int) -> Optional[CustomUser]:
        """Retrieve user by primary key, or None if not found."""
        try:
            return self.model.objects.get(pk=user_id)
        except self.model.DoesNotExist:
            return None

    def get_by_username(self, username: str) -> Optional[CustomUser]:
        """Retrieve user by username, or None if not found."""
        try:
            return self.model.objects.get(username=username)
        except self.model.DoesNotExist:
            return None

    def get_by_email(self, email: str) -> Optional[CustomUser]:
        """Retrieve user by email, or None if not found."""
        try:
            return self.model.objects.get(email=email)
        except self.model.DoesNotExist:
            return None

    def create_user(
        self,
        username: str,
        email: str,
        password: str,
        first_name: str = "",
        last_name: str = "",
        **kwargs
    ) -> CustomUser:
        """
        Create a new user with hashed password.
        
        Uses Django's create_user() to ensure password is hashed.
        """
        user = self.model.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            **kwargs
        )
        logger.info("Created new user: %s (id=%s)", user.username, user.pk)
        return user

    def get_all_active(self) -> QuerySet:
        """Return queryset of all active users."""
        return self.model.objects.filter(is_active=True)

    def exists_by_username(self, username: str) -> bool:
        """Check if a user with this username exists."""
        return self.model.objects.filter(username=username).exists()

    def exists_by_email(self, email: str) -> bool:
        """Check if a user with this email exists."""
        return self.model.objects.filter(email=email).exists()