# from django.shortcuts import render

# Create your views here.
"""
accounts/views.py

API endpoints for user registration, authentication, and user data.
"""

import logging

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from accounts.serializers import RegisterSerializer, UserSerializer, UserMiniSerializer
from accounts.services import AuthService, UserService
from common.throttling import LoginRateThrottle
from common.exceptions import ValidationError

logger = logging.getLogger(__name__)



class RegisterView(APIView):
    """
    POST /api/accounts/register/
    
    Create a new user account. No authentication required.
    """

    permission_classes = [AllowAny]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.auth_service = AuthService()

    def post(self, request: Request) -> Response:
        """Register a new user."""
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            user = self.auth_service.register(serializer.validated_data)
            logger.info("New user registered via API: %s", user.username)
            return Response(
                UserSerializer(user).data,
                status=status.HTTP_201_CREATED,
            )
        except ValidationError as e:
            logger.warning("Registration validation error: %s", str(e))
            return Response(
                {"detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class LoginView(TokenObtainPairView):
    """
    POST /api/accounts/login/
    
    Get JWT access and refresh tokens.
    Rate limited to 5 requests per minute per IP.
    """

    throttle_classes = [LoginRateThrottle]


class CurrentUserView(APIView):
    """
    GET /api/accounts/me/
    
    Return the currently authenticated user's profile.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        """Return current user's profile."""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class UserListView(APIView):
    """
    GET /api/accounts/users/
    
    Return list of all active users (for assignee dropdowns).
    """

    permission_classes = [IsAuthenticated]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.user_service = UserService()

    def get(self, request: Request) -> Response:
        """Return all active users."""
        users = self.user_service.get_all_users()
        serializer = UserMiniSerializer(users, many=True)
        return Response(serializer.data)