"""
common/throttling.py

Custom throttle classes for rate limiting API endpoints.
These are used in REST_FRAMEWORK settings (DEFAULT_THROTTLE_RATES).
"""

from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class LoginRateThrottle(AnonRateThrottle):
    """
    Throttle for login endpoint.
    
    Limits to 5 requests per minute per IP address.
    Configured via REST_FRAMEWORK['DEFAULT_THROTTLE_RATES']['login'].
    """

    scope = "login"


class CreateRateThrottle(UserRateThrottle):
    """
    Throttle for create operations (issues, comments).
    
    Limits to 30 requests per minute per authenticated user.
    Configured via REST_FRAMEWORK['DEFAULT_THROTTLE_RATES']['create'].
    """

    scope = "create"