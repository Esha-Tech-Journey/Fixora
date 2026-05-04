"""
Integration tests for accounts API endpoints.

Tests registration, login, token refresh, and user retrieval endpoints.
"""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


# ============================================================================
# Test Data Builders (DRY Principle)
# ============================================================================

class RegistrationDataBuilder:
    """Builder pattern for creating test registration data."""
    
    def __init__(self):
        self._data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "StrongPass123!",
            "password_confirm": "StrongPass123!"
        }
    
    def with_username(self, username):
        self._data["username"] = username
        return self
    
    def with_email(self, email):
        self._data["email"] = email
        return self
    
    def with_password(self, password, confirm=None):
        self._data["password"] = password
        self._data["password_confirm"] = confirm if confirm is not None else password
        return self
    
    def with_mismatched_passwords(self):
        self._data["password_confirm"] = "Different123!"
        return self
    
    def build(self):
        return self._data.copy()


# ============================================================================
# Constants (Single Source of Truth)
# ============================================================================

REGISTER_URL = "accounts:register"
LOGIN_URL = "accounts:login"
TOKEN_REFRESH_URL = "accounts:token-refresh"
CURRENT_USER_URL = "accounts:current-user"
USER_LIST_URL = "accounts:user-list"


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def api_client():
    """Return an API client for making requests."""
    return APIClient()


@pytest.fixture
def create_user(db):
    """Factory fixture to create test users."""
    def _create_user(username="testuser", email="test@example.com", password="TestPass123!", **kwargs):
        return User.objects.create_user(
            username=username,
            email=email,
            password=password,
            **kwargs
        )
    return _create_user


@pytest.fixture
def registration_builder():
    """Return a fresh RegistrationDataBuilder instance for each test."""
    return RegistrationDataBuilder()


@pytest.fixture
def authenticated_client(api_client, create_user):
    """Return an authenticated API client with Bearer token."""
    # Use unique credentials to avoid conflicts
    username = "auth_fixture_user"
    password = "AuthFixture123!"
    
    user = create_user(
        username=username,
        email=f"{username}@example.com",
        password=password,
    )

    # Avoid login endpoint throttling in repeated test setup calls.
    token = str(RefreshToken.for_user(user).access_token)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    
    return api_client



# ============================================================================
# Registration Tests
# ============================================================================

class TestRegistrationAPI:
    """Test suite for user registration endpoint."""

    @pytest.mark.django_db
    def test_register_success(self, api_client, registration_builder):
        """Test successful user registration returns 201 and creates user."""
        url = reverse(REGISTER_URL)
        data = registration_builder.with_username("newuser").with_email("newuser@example.com").build()
        
        initial_count = User.objects.count()
        
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 201
        assert User.objects.count() == initial_count + 1
        assert response.data['username'] == "newuser"
        assert response.data['email'] == "newuser@example.com"
        assert 'password' not in response.data
        assert 'confirm_password' not in response.data
        
        user = User.objects.get(username="newuser")
        assert user.check_password("StrongPass123!")

    @pytest.mark.django_db
    def test_register_password_mismatch(self, api_client, registration_builder):
        """Test registration with mismatched passwords returns 400."""
        url = reverse(REGISTER_URL)
        data = registration_builder.with_username("mismatch_user").with_email("mismatch@example.com").with_mismatched_passwords().build()
        
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 400
        assert User.objects.filter(username="mismatch_user").count() == 0

    @pytest.mark.django_db
    @pytest.mark.parametrize("password,description", [
        ("weakpass123!", "no uppercase"),
        ("WEAKPASS123!", "no lowercase"),
        ("WeakPassword!", "no digit"),
        ("WeakPassword123", "no special char"),
        ("Short1!", "too short"),
    ])
    def test_register_weak_password(self, api_client, registration_builder, password, description):
        """Test registration with various weak passwords returns 400."""
        url = reverse(REGISTER_URL)
        username = f"weak_{description.replace(' ', '_')}"
        data = registration_builder.with_username(username).with_email(f"{username}@example.com").with_password(password).build()
        
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 400, f"Failed for password {description}"
        assert User.objects.filter(username=username).count() == 0

    @pytest.mark.django_db
    def test_register_duplicate_username(self, api_client, create_user, registration_builder):
        """Test registration with existing username returns 400."""
        create_user(username="existinguser", email="existing@example.com")
        
        url = reverse(REGISTER_URL)
        data = registration_builder.with_username("existinguser").with_email("different@example.com").build()
        
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 400
        assert User.objects.filter(username="existinguser").count() == 1

    @pytest.mark.django_db
    def test_register_duplicate_email(self, api_client, create_user, registration_builder):
        """Test registration with existing email returns 400."""
        create_user(username="user1", email="duplicate@example.com")
        
        url = reverse(REGISTER_URL)
        data = registration_builder.with_username("user2").with_email("duplicate@example.com").build()
        
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 400
        assert User.objects.filter(username="user2").count() == 0

    @pytest.mark.django_db
    def test_register_works_despite_global_auth_default(self, api_client, registration_builder):
        """Test that register endpoint allows anonymous access despite global IsAuthenticated."""
        url = reverse(REGISTER_URL)
        data = registration_builder.with_username("anonuser").with_email("anon@example.com").build()
        
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 201
        assert User.objects.filter(username="anonuser").exists()




# ============================================================================
# Login Tests
# ============================================================================

class TestLoginAPI:
    """Test suite for login endpoint."""

    @pytest.mark.django_db
    def test_login_valid_credentials(self, api_client, create_user):
        """Test login with valid credentials returns 200 with access and refresh tokens."""
        username, password = "loginuser", "LoginPass123!"
        create_user(username=username, email=f"{username}@example.com", password=password)
        
        url = reverse(LOGIN_URL)
        data = {"username": username, "password": password}
        
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 200
        assert 'access' in response.data
        assert 'refresh' in response.data
        assert len(response.data['access']) > 0
        assert len(response.data['refresh']) > 0

    @pytest.mark.django_db
    def test_login_invalid_credentials(self, api_client, create_user):
        """Test login with invalid credentials returns 401."""
        create_user(username="loginuser", email="login@example.com", password="LoginPass123!")
        
        url = reverse(LOGIN_URL)
        data = {"username": "loginuser", "password": "WrongPassword123!"}
        
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 401

    @pytest.mark.django_db
    def test_login_nonexistent_user(self, api_client):
        """Test login with non-existent username returns 401."""
        url = reverse(LOGIN_URL)
        data = {"username": "nonexistent", "password": "SomePass123!"}
        
        response = api_client.post(url, data, format='json')
        
        assert response.status_code == 401




# ============================================================================
# Token Refresh Tests
# ============================================================================

class TestTokenRefreshAPI:
    """Test suite for token refresh endpoint."""

    @pytest.mark.django_db
    def test_token_refresh_valid(self, api_client, create_user):
        """Test token refresh with valid refresh token returns new access token."""
        username, password = "refreshuser", "RefreshPass123!"
        create_user(username=username, email=f"{username}@example.com", password=password)
        
        # Login to get tokens
        login_url = reverse(LOGIN_URL)
        login_response = api_client.post(login_url, {
            "username": username,
            "password": password
        }, format='json')
        
        refresh_token = login_response.data['refresh']
        
        # Use refresh token
        refresh_url = reverse(TOKEN_REFRESH_URL)
        response = api_client.post(refresh_url, {"refresh": refresh_token}, format='json')
        
        assert response.status_code == 200
        assert 'access' in response.data
        assert len(response.data['access']) > 0

    @pytest.mark.django_db
    def test_token_refresh_invalid(self, api_client):
        """Test token refresh with invalid token returns 401."""
        url = reverse(TOKEN_REFRESH_URL)
        response = api_client.post(url, {"refresh": "invalid.token.here"}, format='json')
        
        assert response.status_code == 401




# ============================================================================
# Current User Tests
# ============================================================================

class TestCurrentUserAPI:
    """Test suite for current user endpoint."""

    @pytest.mark.django_db
    def test_get_current_user_authenticated(self, authenticated_client):
        """Test getting current user profile with authentication returns 200."""
        url = reverse(CURRENT_USER_URL)
        response = authenticated_client.get(url)
        
        assert response.status_code == 200
        assert 'id' in response.data
        assert 'username' in response.data
        assert 'email' in response.data
        assert 'password' not in response.data

    @pytest.mark.django_db
    def test_get_current_user_unauthenticated(self, api_client):
        """Test getting current user without authentication returns 401."""
        url = reverse(CURRENT_USER_URL)
        response = api_client.get(url)
        
        assert response.status_code == 401




# ============================================================================
# User List Tests
# ============================================================================

class TestUserListAPI:
    """Test suite for user list endpoint."""

    @pytest.mark.django_db
    def test_user_list_authenticated(self, authenticated_client, create_user):
        """Test getting user list with authentication returns active users only."""
        # Create additional users
        create_user(username="active1", email="active1@example.com", is_active=True)
        create_user(username="active2", email="active2@example.com", is_active=True)
        create_user(username="inactive1", email="inactive1@example.com", is_active=False)
        
        url = reverse(USER_LIST_URL)
        response = authenticated_client.get(url)
        
        assert response.status_code == 200
        
        # Extract user list (handle both paginated and non-paginated responses)
        users = response.data if isinstance(response.data, list) else response.data['results']
        
        # Verify active users present, inactive absent
        usernames = [user['username'] for user in users]
        assert "active1" in usernames
        assert "active2" in usernames
        assert "inactive1" not in usernames
        
        # Verify required fields present
        for user in users:
            assert 'id' in user
            assert 'username' in user
            assert 'email' in user

    @pytest.mark.django_db
    def test_user_list_unauthenticated(self, api_client):
        """Test getting user list without authentication returns 401."""
        url = reverse(USER_LIST_URL)
        response = api_client.get(url)
        
        assert response.status_code == 401

