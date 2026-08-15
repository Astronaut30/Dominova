from django.contrib import admin
from .models import Task, ChecklistItem, TaskAttachment, TaskComment, TaskStatusHistory


class ChecklistItemInline(admin.TabularInline):
    model = ChecklistItem
    extra = 1


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'project', 'assignee', 'priority', 'status', 'due_date', 'is_overdue')
    list_filter = ('status', 'priority', 'project')
    search_fields = ('title', 'description')
    inlines = [ChecklistItemInline]


admin.site.register(TaskAttachment)
admin.site.register(TaskComment)
admin.site.register(TaskStatusHistory)
