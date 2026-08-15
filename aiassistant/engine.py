"""
Dominova AI Assistant engine.

This is a rule-based query engine: it matches the question against known
intents and answers directly from the database, exactly the way the PRD
describes ("Who has no work today?", "Who is overloaded?", etc). It needs
no external API key, so it works out of the box.

To upgrade to a real LLM later (e.g. for free-text summaries beyond these
canned intents), plug an Anthropic API call in `_fallback_answer()` -- send
it the same context dict this module already builds, and let the model
write the prose. Everything here is written so that swap is a single
function change.
"""
from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from django.utils import timezone

from projects.models import Project
from tasks.models import Task

User = get_user_model()

OVERLOAD_THRESHOLD = 5  # open tasks considered "overloaded"


def _no_work_today():
    today = timezone.localdate()
    employees = User.objects.filter(role__in=['employee', 'manager'], is_active=True)
    idle = employees.annotate(
        open_today=Count('tasks', filter=Q(tasks__status__in=['todo', 'in_progress']) &
                          (Q(tasks__due_date=today) | Q(tasks__due_date__isnull=True)))
    ).filter(open_today=0)
    if not idle:
        return "Everyone has at least one task assigned today. Nice."
    names = ", ".join(u.get_full_name() or u.username for u in idle)
    return f"{idle.count()} people have no work assigned today: {names}."


def _overloaded():
    employees = User.objects.filter(role__in=['employee', 'manager'], is_active=True).annotate(
        open_count=Count('tasks', filter=~Q(tasks__status='done'))
    ).filter(open_count__gte=OVERLOAD_THRESHOLD).order_by('-open_count')
    if not employees:
        return f"No one currently has {OVERLOAD_THRESHOLD}+ open tasks. Workload looks balanced."
    lines = [f"{u.get_full_name() or u.username} — {u.open_count} open tasks" for u in employees]
    return "Overloaded team members:\n" + "\n".join(lines)


def _projects_at_risk():
    risky = Project.objects.filter(health__in=['at_risk', 'blocked']).exclude(status='completed')
    overdue = Project.objects.filter(deadline__lt=timezone.localdate()).exclude(status='completed')
    combined = (risky | overdue).distinct()
    if not combined:
        return "No projects are currently at risk or overdue."
    lines = [f"{p.name} — health: {p.get_health_display()}, progress: {p.progress}%"
             + (f", deadline passed ({p.deadline})" if p.is_overdue else "")
             for p in combined]
    return "Projects needing attention:\n" + "\n".join(lines)


def _todays_progress():
    today = timezone.localdate()
    completed = Task.objects.filter(completed_at__date=today)
    blocked = Task.objects.filter(status='blocked')
    in_progress = Task.objects.filter(status='in_progress')
    return (
        f"Today: {completed.count()} tasks completed, "
        f"{in_progress.count()} in progress, "
        f"{blocked.count()} blocked across the company."
    )


def _weekly_report():
    week_ago = timezone.localdate() - timezone.timedelta(days=7)
    completed = Task.objects.filter(completed_at__date__gte=week_ago)
    created = Task.objects.filter(created_at__date__gte=week_ago)
    active_projects = Project.objects.filter(status='active').count()
    lines = [
        f"Weekly report ({week_ago} to {timezone.localdate()}):",
        f"- {created.count()} tasks created",
        f"- {completed.count()} tasks completed",
        f"- {active_projects} active projects",
    ]
    by_project = completed.values('project__name').annotate(n=Count('id')).order_by('-n')[:5]
    if by_project:
        lines.append("Top project completions:")
        for row in by_project:
            lines.append(f"  • {row['project__name'] or 'Unassigned'}: {row['n']}")
    return "\n".join(lines)


def _suggest_redistribution():
    overloaded = User.objects.filter(role__in=['employee', 'manager'], is_active=True).annotate(
        open_count=Count('tasks', filter=~Q(tasks__status='done'))
    ).filter(open_count__gte=OVERLOAD_THRESHOLD).order_by('-open_count')
    underloaded = User.objects.filter(role__in=['employee', 'manager'], is_active=True).annotate(
        open_count=Count('tasks', filter=~Q(tasks__status='done'))
    ).filter(open_count__lte=1).order_by('open_count')

    if not overloaded:
        return "No one is overloaded, so no redistribution is needed right now."
    if not underloaded:
        return "Some people are overloaded, but no one currently has spare capacity to take work."

    suggestions = []
    for over_user in overloaded[:3]:
        for under_user in underloaded[:2]:
            suggestions.append(
                f"Move a task from {over_user.get_full_name() or over_user.username} "
                f"({over_user.open_count} open) to "
                f"{under_user.get_full_name() or under_user.username} "
                f"({under_user.open_count} open)."
            )
    return "Suggested redistribution:\n" + "\n".join(suggestions)


INTENTS = [
    (['no work', 'idle', "doesn't have work", 'without work'], _no_work_today),
    (['overload', 'too much work', 'overworked'], _overloaded),
    (['at risk', 'risky project', 'in trouble'], _projects_at_risk),
    (['summarize', 'summary', "today's progress", 'progress today'], _todays_progress),
    (['weekly report', 'week report', 'this week'], _weekly_report),
    (['redistribut', 'rebalance', 'reassign'], _suggest_redistribution),
]


def _fallback_answer(question):
    return (
        "I can help with: who has no work today, who is overloaded, which "
        "projects are at risk, today's progress summary, a weekly report, or "
        "task redistribution suggestions. Try asking one of those."
    )


def answer(question: str) -> str:
    q = question.lower()
    for keywords, handler in INTENTS:
        if any(k in q for k in keywords):
            return handler()
    return _fallback_answer(question)
