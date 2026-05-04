"""
accounts/serializers.py

Serializers for user registration, authentication, and user data.
"""

from rest_framework import serializers

from accounts.models import CustomUser


class RegisterSerializer(serializers.Serializer):
    """
    Serializer for user registration.
    
    Validates field types and required fields.
    Business logic validation (password strength, uniqueness)
    is handled in the service layer.
    """

    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    first_name = serializers.CharField(max_length=150, required=False, default="")
    last_name = serializers.CharField(max_length=150, required=False, default="")


class UserSerializer(serializers.ModelSerializer):
    """
    Full user profile serializer.
    
    Used for returning user details (e.g., /api/accounts/me/).
    """

    class Meta:
        model = CustomUser
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "date_joined",
        ]
        read_only_fields = fields


class UserMiniSerializer(serializers.ModelSerializer):
    """
    Minimal user serializer.
    
    Used for dropdowns, assignee lists, etc.
    """

    class Meta:
        model = CustomUser
        fields = ["id", "username", "email"]
        read_only_fields = fields