from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .models import Task, ChecklistItem, TaskStatusHistory
from .forms import TaskForm, QuickTaskUpdateForm, ChecklistItemForm, TaskCommentForm, TaskAttachmentForm


def _visible_tasks(user):
    if user.is_founder:
        return Task.objects.all()
    if user.is_manager:
        return Task.objects.filter(project__manager=user) | Task.objects.filter(assignee=user)
    return Task.objects.filter(assignee=user)


@login_required
def today_tasks(request):
    """Employees always land here first, per the PRD's daily workflow."""
    today = timezone.localdate()
    tasks = _visible_tasks(request.user).distinct().select_related('project', 'assignee')

    my_today = tasks.filter(assignee=request.user).exclude(status='done').order_by('priority', 'due_date')
    overdue = tasks.filter(assignee=request.user, due_date__lt=today).exclude(status='done')
    upcoming = tasks.filter(assignee=request.user, due_date__gt=today).exclude(status='done')

    quick_forms = {t.id: QuickTaskUpdateForm(instance=t) for t in my_today}

    return render(request, 'tasks/today.html', {
        'my_today': my_today,
        'overdue': overdue,
        'upcoming': upcoming,
        'quick_forms': quick_forms,
        'today': today,
    })


@login_required
def task_board(request):
    """Kanban-style board grouped by status, for managers/founder oversight."""
    tasks = _visible_tasks(request.user).distinct().select_related('project', 'assignee')
    project_id = request.GET.get('project')
    if project_id:
        tasks = tasks.filter(project_id=project_id)

    columns = [(code, label, tasks.filter(status=code)) for code, label in Task.Status.choices]
    return render(request, 'tasks/board.html', {'columns': columns})


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if request.method == 'POST':
        if 'body' in request.POST:
            form = TaskCommentForm(request.POST)
            if form.is_valid():
                c = form.save(commit=False)
                c.task = task
                c.author = request.user
                c.save()
        elif 'checklist_text' in request.POST:
            text = request.POST.get('checklist_text', '').strip()
            if text:
                ChecklistItem.objects.create(task=task, text=text, order=task.checklist_items.count())
        elif 'file' in request.FILES:
            att_form = TaskAttachmentForm(request.POST, request.FILES)
            if att_form.is_valid():
                a = att_form.save(commit=False)
                a.task = task
                a.uploaded_by = request.user
                a.save()
        return redirect('tasks:detail', pk=pk)

    return render(request, 'tasks/task_detail.html', {
        'task': task,
        'comment_form': TaskCommentForm(),
        'attachment_form': TaskAttachmentForm(),
        'checklist_items': task.checklist_items.all(),
        'history': task.history.all()[:20],
    })


@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user
            task.save()
            TaskStatusHistory.objects.create(
                task=task, old_status='', new_status=task.status,
                changed_by=request.user, note='Task created'
            )
            messages.success(request, f"Task '{task.title}' created.")
            return redirect('tasks:detail', pk=task.pk)
    else:
        initial = {}
        project_id = request.GET.get('project')
        if project_id:
            initial['project'] = project_id
        form = TaskForm(initial=initial)

    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'New Task'})


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk)
    old_status = task.status
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            task = form.save()
            if task.status != old_status:
                TaskStatusHistory.objects.create(
                    task=task, old_status=old_status, new_status=task.status, changed_by=request.user
                )
            messages.success(request, "Task updated.")
            return redirect('tasks:detail', pk=pk)
    else:
        form = TaskForm(instance=task)

    return render(request, 'tasks/task_form.html', {'form': form, 'title': f'Edit {task.title}'})


@login_required
def task_quick_update(request, pk):
    """Used from Today's Tasks: mark in-progress / blocked / done in one click."""
    task = get_object_or_404(Task, pk=pk, assignee=request.user)
    old_status = task.status
    if request.method == 'POST':
        form = QuickTaskUpdateForm(request.POST, instance=task)
        if form.is_valid():
            task = form.save()
            if task.status != old_status:
                TaskStatusHistory.objects.create(
                    task=task, old_status=old_status, new_status=task.status, changed_by=request.user
                )
            messages.success(request, f"'{task.title}' marked {task.get_status_display()}.")
    return redirect('tasks:today')


@login_required
def checklist_toggle(request, item_id):
    item = get_object_or_404(ChecklistItem, pk=item_id)
    item.is_done = not item.is_done
    item.save()
    return redirect('tasks:detail', pk=item.task_id)
