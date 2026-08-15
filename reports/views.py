from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render
from openpyxl import Workbook
from openpyxl.styles import Font

from accounts.models import AttendanceLog
from projects.models import Project
from tasks.models import Task

User = get_user_model()


def _styled_sheet(wb, title, headers):
    ws = wb.active if wb.active.title == 'Sheet' and not wb.sheetnames[1:] else wb.create_sheet(title)
    ws.title = title
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    return ws


def _apply_filters(qs, request, employee_field, project_field=None, date_field=None):
    employee_id = request.GET.get('employee')
    if employee_id and employee_field:
        qs = qs.filter(**{employee_field: employee_id})
    project_id = request.GET.get('project')
    if project_id and project_field:
        qs = qs.filter(**{project_field: project_id})
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    if date_field:
        if date_from:
            qs = qs.filter(**{f'{date_field}__gte': date_from})
        if date_to:
            qs = qs.filter(**{f'{date_field}__lte': date_to})
    return qs


@login_required
def reports_home(request):
    return render(request, 'reports/home.html', {
        'employees': User.objects.filter(is_active=True),
        'projects': Project.objects.all(),
    })


@login_required
def export_tasks(request):
    tasks = _apply_filters(Task.objects.select_related('project', 'assignee'), request,
                            'assignee_id', 'project_id', 'due_date')
    wb = Workbook()
    ws = _styled_sheet(wb, 'Tasks', ['Title', 'Project', 'Assignee', 'Priority', 'Status',
                                      'Due Date', 'Est. Hours', 'Actual Hours', 'Completed At'])
    for t in tasks:
        ws.append([t.title, t.project.name if t.project else '', str(t.assignee or ''),
                   t.get_priority_display(), t.get_status_display(),
                   str(t.due_date or ''), float(t.estimated_effort_hours or 0),
                   float(t.actual_effort_hours or 0), str(t.completed_at or '')])
    return _excel_response(wb, 'tasks_report.xlsx')


@login_required
def export_attendance(request):
    logs = _apply_filters(AttendanceLog.objects.select_related('user'), request, 'user_id', None, 'date')
    wb = Workbook()
    ws = _styled_sheet(wb, 'Attendance', ['Employee', 'Date', 'Check In', 'Check Out', 'Daily Note'])
    for log in logs:
        ws.append([str(log.user), str(log.date), str(log.check_in or ''),
                   str(log.check_out or ''), log.daily_note])
    return _excel_response(wb, 'attendance_report.xlsx')


@login_required
def export_projects(request):
    projects = Project.objects.all()
    project_id = request.GET.get('project')
    if project_id:
        projects = projects.filter(id=project_id)
    wb = Workbook()
    ws = _styled_sheet(wb, 'Projects', ['Name', 'Manager', 'Priority', 'Health', 'Status',
                                         'Progress %', 'Start Date', 'Deadline'])
    for p in projects:
        ws.append([p.name, str(p.manager or ''), p.get_priority_display(), p.get_health_display(),
                   p.get_status_display(), p.progress, str(p.start_date or ''), str(p.deadline or '')])
    return _excel_response(wb, 'projects_report.xlsx')


@login_required
def export_productivity(request):
    """Per-employee: tasks completed vs open, and total logged hours."""
    from django.db.models import Count, Sum, Q
    employees = User.objects.filter(is_active=True).annotate(
        completed=Count('tasks', filter=Q(tasks__status='done')),
        open_tasks=Count('tasks', filter=~Q(tasks__status='done')),
        hours_logged=Sum('tasks__actual_effort_hours'),
    )
    wb = Workbook()
    ws = _styled_sheet(wb, 'Productivity', ['Employee', 'Role', 'Completed Tasks',
                                             'Open Tasks', 'Hours Logged'])
    for u in employees:
        ws.append([str(u), u.get_role_display(), u.completed, u.open_tasks,
                   float(u.hours_logged or 0)])
    return _excel_response(wb, 'productivity_report.xlsx')


def _excel_response(wb, filename):
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename={filename}'
    wb.save(response)
    return response
