from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Task
from notifications.models import Notification


@receiver(post_save, sender=Task)
def notify_on_task_events(sender, instance, created, **kwargs):
    task = instance
    if not task.assignee:
        return

    if created:
        Notification.objects.create(
            recipient=task.assignee,
            kind=Notification.Kind.ASSIGNMENT,
            message=f"You were assigned a new task: '{task.title}'",
            link=task.get_absolute_url(),
        )
    elif task.status == Task.Status.BLOCKED and task.project and task.project.manager:
        Notification.objects.create(
            recipient=task.project.manager,
            kind=Notification.Kind.BLOCKED,
            message=f"'{task.title}' ({task.assignee}) is blocked: {task.blocked_reason or 'no reason given'}",
            link=task.get_absolute_url(),
        )
    elif task.status == Task.Status.IN_REVIEW and task.project and task.project.manager:
        Notification.objects.create(
            recipient=task.project.manager,
            kind=Notification.Kind.REVIEW,
            message=f"'{task.title}' by {task.assignee} is ready for review",
            link=task.get_absolute_url(),
        )
