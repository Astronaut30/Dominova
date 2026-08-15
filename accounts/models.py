from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Extends Django's built-in user with the three Dominova roles.
    Everything downstream (dashboard, permissions, task assignment)
    keys off this `role` field.
    """

    class Role(models.TextChoices):
        FOUNDER = 'founder', 'Founder'
        MANAGER = 'manager', 'Manager'
        EMPLOYEE = 'employee', 'Employee/Intern'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.EMPLOYEE)
    job_title = models.CharField(max_length=120, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    manager = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='direct_reports', limit_choices_to={'role': 'manager'}
    )
    is_available = models.BooleanField(default=True, help_text="Toggled off when on leave/unavailable")

    @property
    def is_founder(self):
        return self.role == self.Role.FOUNDER

    @property
    def is_manager(self):
        return self.role == self.Role.MANAGER

    @property
    def is_employee(self):
        return self.role == self.Role.EMPLOYEE

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"


class AttendanceLog(models.Model):
    """One row per user per day: check-in/out + optional daily note."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendance_logs')
    date = models.DateField(auto_now_add=True)
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    daily_note = models.TextField(blank=True, help_text="What did you work on today?")

    class Meta:
        unique_together = ('user', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.user} - {self.date}"
