"""
issues/admin.py

Django admin configuration for Issue model.
"""

from django.contrib import admin

from issues.models import Issue


@admin.register(Issue)
class IssueAdmin(admin.ModelAdmin):
    """Admin interface for Issue model."""

    list_display = [
        'id',
        'title',
        'status',
        'priority',
        'reporter',
        'assignee',
        'created_at',
    ]

    list_filter = [
        'status',
        'priority',
        'created_at',
        'is_deleted',
    ]

    search_fields = [
        'title',
        'description',
    ]

    ordering = ['-created_at']

    list_per_page = 20

    fields = [
        'title',
        'description',
        'status',
        'priority',
        'tags',
        'reporter',
        'assignee',
        'due_date',
        'is_deleted',
        'created_at',
        'updated_at',
    ]

    readonly_fields = [
        'created_at',
        'updated_at',
    ]
