from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render, get_object_or_404

User = get_user_model()


@login_required
def team_list(request):
    """
    People + availability + workload, per PRD. Workload = count of
    open (not done/blocked) tasks assigned to each person.
    """
    users = User.objects.filter(is_active=True).annotate(
        open_task_count=Count('tasks', filter=~Q(tasks__status__in=['done'])),
        blocked_task_count=Count('tasks', filter=Q(tasks__status='blocked')),
    ).order_by('role', 'first_name')

    role = request.GET.get('role')
    if role:
        users = users.filter(role=role)

    return render(request, 'team/team_list.html', {
        'users': users,
        'role_choices': User.Role.choices,
    })


@login_required
def member_detail(request, pk):
    member = get_object_or_404(User, pk=pk)
    tasks = member.tasks.select_related('project').order_by('-priority', 'due_date')
    return render(request, 'team/member_detail.html', {
        'member': member,
        'tasks': tasks,
        'projects': member.projects.all(),
    })
