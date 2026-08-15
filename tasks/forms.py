from django import forms
from .models import Task, ChecklistItem, TaskComment, TaskAttachment


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'project', 'assignee', 'priority', 'status',
                  'due_date', 'estimated_effort_hours', 'actual_effort_hours', 'blocked_reason']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'blocked_reason': forms.Textarea(attrs={'rows': 2}),
        }


class QuickTaskUpdateForm(forms.ModelForm):
    """Small form used inline on Today's Tasks: just status + blocked reason."""
    class Meta:
        model = Task
        fields = ['status', 'blocked_reason', 'actual_effort_hours']
        widgets = {'blocked_reason': forms.TextInput(attrs={'placeholder': 'Why is this blocked?'})}


class ChecklistItemForm(forms.ModelForm):
    class Meta:
        model = ChecklistItem
        fields = ['text']


class TaskCommentForm(forms.ModelForm):
    class Meta:
        model = TaskComment
        fields = ['body']
        widgets = {'body': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Add a comment...'})}


class TaskAttachmentForm(forms.ModelForm):
    class Meta:
        model = TaskAttachment
        fields = ['file']
