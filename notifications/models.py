from django.conf import settings
from django.db import models


class Notification(models.Model):
    class Kind(models.TextChoices):
        ASSIGNMENT = 'assignment', 'New Assignment'
        DEADLINE = 'deadline', 'Approaching Deadline'
        BLOCKED = 'blocked', 'Blocked Task'
        REVIEW = 'review', 'Review Request'
        ANNOUNCEMENT = 'announcement', 'Announcement'

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    kind = models.CharField(max_length=20, choices=Kind.choices)
    message = models.CharField(max_length=255)
    link = models.CharField(max_length=255, blank=True, help_text="Relative URL to send the user to")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_kind_display()} -> {self.recipient}"
