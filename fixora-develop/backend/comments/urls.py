"""
comments/urls.py

Registers CommentViewSet endpoints under /api/comments/.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter
 
from comments.views import CommentViewSet
 
router = DefaultRouter()
router.register("", CommentViewSet, basename="comment")
 
 
urlpatterns = [
    path("", include(router.urls)),
]