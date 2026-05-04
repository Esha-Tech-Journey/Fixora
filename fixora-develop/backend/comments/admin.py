from django.contrib import admin

# Register your models here.
"""
comments/admin.py

Django admin configuration for Comment model.
Comments are read-only in admin (no editing/deleting).
"""

from django.contrib import admin
from django.utils.html import format_html

from comments.models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """
    Admin interface for Comment model.
    
    Features:
    - List view shows key info (issue, author, text preview, date)
    - Filter by issue, author, date
    - Search by comment text
    - Read-only (cannot edit/delete comments)
    """

    # ── List View Configuration ──────────────────────────────────────────

    list_display = [
        'id',
        'issue_link',
        'author_link',
        'text_preview',
        'created_at',
    ]

    list_filter = [
        'created_at',
        'author',
        'issue',
    ]

    search_fields = [
        'text',
        'author__username',
        'issue__title',
    ]

    ordering = ['-created_at']  # Newest first in admin

    list_per_page = 20

    # ── Detail View Configuration ─────────────────────────────────────────

    fields = [
        'issue',
        'author',
        'text',
        'created_at',
    ]

    readonly_fields = [
        'issue',
        'author',
        'text',
        'created_at',
    ]

    # ── Permissions (Read-Only) ───────────────────────────────────────────

    def has_add_permission(self, request):
        """Disable 'Add Comment' button (comments created via API only)."""
        return False

    def has_change_permission(self, request, obj=None):
        """Disable editing (comments are permanent)."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Disable deleting (comments are permanent)."""
        return False

    # ── Custom Display Methods ────────────────────────────────────────────

    @admin.display(description='Issue', ordering='issue__title')
    def issue_link(self, obj):
        """Display issue as clickable link."""
        return format_html(
            '<a href="/admin/issues/issue/{}/change/">Issue #{}: {}</a>',
            obj.issue.id,
            obj.issue.id,
            obj.issue.title,
        )

    @admin.display(description='Author', ordering='author__username')
    def author_link(self, obj):
        """Display author as clickable link."""
        return format_html(
            '<a href="/admin/accounts/customuser/{}/change/">{}</a>',
            obj.author.id,
            obj.author.username,
        )

    @admin.display(description='Comment')
    def text_preview(self, obj):
        """Show first 100 characters of comment text."""
        if len(obj.text) > 100:
            return obj.text[:100] + '...'
        return obj.text