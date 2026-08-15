from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from .models import Project
from .forms import ProjectForm, ProjectCommentForm, ProjectAttachmentForm, MilestoneForm


def _visible_projects(user):
    """Founders see everything; managers see projects they run;
    employees see projects they're on the team for."""
    if user.is_founder:
        return Project.objects.all()
    if user.is_manager:
        return Project.objects.filter(manager=user)
    return Project.objects.filter(team=user)


@login_required
def project_list(request):
    projects = _visible_projects(request.user).prefetch_related('team', 'tasks')

    status = request.GET.get('status')
    if status:
        projects = projects.filter(status=status)
    health = request.GET.get('health')
    if health:
        projects = projects.filter(health=health)

    return render(request, 'projects/project_list.html', {
        'projects': projects,
        'status_choices': Project.Status.choices,
        'health_choices': Project.Health.choices,
    })


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)

    if request.method == 'POST' and 'body' in request.POST:
        comment_form = ProjectCommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.project = project
            comment.author = request.user
            comment.save()
            return redirect('projects:detail', pk=pk)
    else:
        comment_form = ProjectCommentForm()

    if request.method == 'POST' and 'file' in request.FILES:
        attachment_form = ProjectAttachmentForm(request.POST, request.FILES)
        if attachment_form.is_valid():
            attachment = attachment_form.save(commit=False)
            attachment.project = project
            attachment.uploaded_by = request.user
            attachment.save()
            return redirect('projects:detail', pk=pk)
    else:
        attachment_form = ProjectAttachmentForm()

    return render(request, 'projects/project_detail.html', {
        'project': project,
        'tasks': project.tasks.all().order_by('status', '-priority'),
        'milestones': project.milestones.all(),
        'comments': project.comments.select_related('author'),
        'comment_form': comment_form,
        'attachment_form': attachment_form,
        'milestone_form': MilestoneForm(),
    })


@login_required
def project_create(request):
    if not (request.user.is_founder or request.user.is_manager):
        messages.error(request, "Only managers and the founder can create projects.")
        return redirect('projects:list')

    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save()
            messages.success(request, f"Project '{project.name}' created.")
            return redirect('projects:detail', pk=project.pk)
    else:
        initial = {'manager': request.user} if request.user.is_manager else {}
        form = ProjectForm(initial=initial)

    return render(request, 'projects/project_form.html', {'form': form, 'title': 'New Project'})


@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not (request.user.is_founder or project.manager_id == request.user.id):
        messages.error(request, "You don't have permission to edit this project.")
        return redirect('projects:detail', pk=pk)

    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, "Project updated.")
            return redirect('projects:detail', pk=pk)
    else:
        form = ProjectForm(instance=project)

    return render(request, 'projects/project_form.html', {'form': form, 'title': f'Edit {project.name}'})


@login_required
def milestone_add(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == 'POST':
        form = MilestoneForm(request.POST)
        if form.is_valid():
            milestone = form.save(commit=False)
            milestone.project = project
            milestone.save()
    return redirect('projects:detail', pk=pk)
