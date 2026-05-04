"""
accounts/models.py

Defines the CustomUser model for the Fixora Issue Tracker.

CustomUser extends Django's AbstractUser and enforces a unique email address,
which is required for account identification and communication features.
All other standard user fields (username, password, first_name, last_name,
is_staff, is_active, date_joined, last_login) are inherited from AbstractUser.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """
    Custom user model for Fixora Issue Tracker.

    Extends AbstractUser with a unique, required email field.
    This model is referenced by AUTH_USER_MODEL = 'accounts.CustomUser'
    in the project settings.

    Inherited fields from AbstractUser:
        - username       : unique login identifier
        - password       : hashed password
        - first_name     : optional first name
        - last_name      : optional last name
        - is_staff       : admin site access flag
        - is_active      : soft-disable account flag
        - date_joined    : timestamp of account creation
        - last_login     : timestamp of most recent login
    """

    email = models.EmailField(
        unique=True,
        verbose_name="email address",
        help_text="Required. A valid, unique email address.",
    )

    class Meta:
        db_table = "accounts_customuser"
        ordering = ["-date_joined"]
        verbose_name = "user"
        verbose_name_plural = "users"

    def __str__(self) -> str:
        return self.username
