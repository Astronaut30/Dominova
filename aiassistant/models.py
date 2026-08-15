from django.conf import settings
from django.db import models


class Query(models.Model):
    """Stores every question asked so the founder/managers can see AI usage history."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ai_queries')
    question = models.CharField(max_length=500)
    answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Queries'

    def __str__(self):
        return self.question
