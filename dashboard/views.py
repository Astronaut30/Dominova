from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from aiassistant.engine import _todays_progress, _no_work_today, _projects_at_risk
from projects.models import Project
from tasks.models import Task

User = get_user_model()


@login_required
def home(request):
    user = request.user
    if user.is_founder:
        return founder_dashboard(request)
    if user.is_manager:
        return manager_dashboard(request)
    return employee_dashboard(request)


def founder_dashboard(request):
    """Everything the PRD says the founder must see in under 30 seconds."""
    today = timezone.localdate()

    employees_working = User.objects.filter(
        role__in=['employee', 'manager'], tasks__status='in_progress'
    ).distinct().count()

    no_work = User.objects.filter(role__in=['employee', 'manager'], is_active=True).annotate(
        open_count=Count('tasks', filter=~Q(tasks__status='done'))
    ).filter(open_count=0)

    blocked_employees = User.objects.filter(tasks__status='blocked').distinct()

    active_projects = Project.objects.filter(status='active')
    tasks_completed_today = Task.objects.filter(completed_at__date=today).count()
    overdue_tasks = Task.objects.filter(due_date__lt=today).exclude(status='done')

    alerts = []
    if blocked_employees:
        alerts.append(f"{blocked_employees.count()} employees are blocked right now.")
    if no_work:
        alerts.append(f"{no_work.count()} employees have no work assigned.")
    if overdue_tasks:
        alerts.append(f"{overdue_tasks.count()} tasks are overdue.")
    at_risk = Project.objects.filter(health__in=['at_risk', 'blocked']).exclude(status='completed')
    if at_risk:
        alerts.append(f"{at_risk.count()} projects are at risk or blocked.")

    return render(request, 'dashboard/founder.html', {
        'employees_working': employees_working,
        'no_work_count': no_work.count(),
        'no_work_list': no_work,
        'blocked_employees': blocked_employees,
        'active_projects': active_projects,
        'tasks_completed_today': tasks_completed_today,
        'overdue_tasks': overdue_tasks,
        'ai_summary': _todays_progress(),
        'alerts': alerts,
    })


def manager_dashboard(request):
    user = request.user
    projects = Project.objects.filter(manager=user)
    team_tasks = Task.objects.filter(project__manager=user)
    blocked = team_tasks.filter(status='blocked')
    in_review = team_tasks.filter(status='in_review')
    overdue = team_tasks.filter(due_date__lt=timezone.localdate()).exclude(status='done')

    team_members = User.objects.filter(projects__manager=user).distinct().annotate(
        open_count=Count('tasks', filter=~Q(tasks__status='done'))
    )

    return render(request, 'dashboard/manager.html', {
        'projects': projects,
        'blocked': blocked,
        'in_review': in_review,
        'overdue': overdue,
        'team_members': team_members,
        'today_completed': team_tasks.filter(completed_at__date=timezone.localdate()).count(),
    })


def employee_dashboard(request):
    user = request.user
    today = timezone.localdate()
    my_tasks = Task.objects.filter(assignee=user).exclude(status='done').order_by('priority', 'due_date')
    completed_today = Task.objects.filter(assignee=user, completed_at__date=today).count()
    overdue = my_tasks.filter(due_date__lt=today)

    return render(request, 'dashboard/employee.html', {
        'my_tasks': my_tasks[:8],
        'my_task_count': my_tasks.count(),
        'completed_today': completed_today,
        'overdue': overdue,
        'blocked_count': my_tasks.filter(status='blocked').count(),
    })
