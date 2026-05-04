# from django.conf import settings
# from django.contrib.postgres.fields import ArrayField
# from django.db import models
# from django.utils.translation import gettext_lazy as _




from django.db import models
from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.utils.translation import gettext_lazy as _


class Issue(models.Model):
    
    """MODEL CLASS: Issues

    Returns:
        Relational Table for Issues created for the user.
    """
    
    class Priority(models.TextChoices):
        HIGH = "HIGH", _("HIGH")
        MEDIUM = "MEDIUM", _("MEDIUM")
        LOW = "LOW" , _("LOW")
    
    class Status(models.TextChoices):
        TO_DO = "TO_DO", _("TO_DO")
        IN_PROGRESS = "IN_PROGRESS", _("IN_PROGRESS")
        RESOLVED = "RESOLVED", _("RESOLVED")
        CANCELED = "CANCELED", _("CANCELED")
    
    id = models.BigAutoField(primary_key=True)
    title = models.CharField(max_length=200)
    description = models.CharField(max_length=1000, blank=True)
    priority = models.CharField(
        max_length=6,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )
    status = models.CharField(
        max_length=11,
        choices=Status.choices,
        default=Status.TO_DO
    )
    tags = ArrayField(
        models.CharField(max_length=100),
        blank=True,
        default=list
    )
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL, #need to configure this
        on_delete=models.SET_NULL,
        related_name="reported_issues",
        null=True,
        blank=True,
    )
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="assigned_issues",
        null=True,
        blank=True,
    )
    due_date = models.DateField(
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
        db_table = 'ISSUES'
        verbose_name = 'Issue'
        verbose_name_plural = 'Issues'
        
    def __str__(self):
        return self.title
    
