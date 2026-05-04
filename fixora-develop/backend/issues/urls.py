"""
issues/urls.py

URL routes for issue endpoints.
"""

from django.urls import path

from issues.views import IssueDetailView, IssueListCreateView

app_name = "issues"

urlpatterns = [
    path("", IssueListCreateView.as_view(), name="issue-list-create"),
    path("<int:issue_id>/", IssueDetailView.as_view(), name="issue-detail"),
]
