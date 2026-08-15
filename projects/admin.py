from django.contrib import admin
from .models import Project, Milestone, ProjectAttachment, ProjectComment


class MilestoneInline(admin.TabularInline):
    model = Milestone
    extra = 1


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'manager', 'priority', 'health', 'status', 'deadline', 'progress')
    list_filter = ('priority', 'health', 'status')
    search_fields = ('name', 'description')
    filter_horizontal = ('team',)
    inlines = [MilestoneInline]


admin.site.register(ProjectAttachment)
admin.site.register(ProjectComment)
