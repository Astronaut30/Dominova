from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, AttendanceLog


@admin.register(User)
class DominovaUserAdmin(UserAdmin):
    list_display = ('username', 'first_name', 'last_name', 'role', 'manager', 'is_available', 'is_active')
    list_filter = ('role', 'is_available', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Dominova', {'fields': ('role', 'job_title', 'avatar', 'manager', 'is_available')}),
    )


@admin.register(AttendanceLog)
class AttendanceLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'check_in', 'check_out')
    list_filter = ('date',)
