import datetime

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from projects.models import Project
from tasks.models import Task, ChecklistItem

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with a demo founder, manager, employees, a project and tasks."

    def handle(self, *args, **options):
        if User.objects.filter(username='founder').exists():
            self.stdout.write(self.style.WARNING("Demo data already exists. Skipping."))
            return

        founder = User.objects.create_superuser(
            'founder', 'founder@dominova.com', 'password123',
            first_name='Fay', last_name='Founder', role='founder',
        )
        manager = User.objects.create_user(
            'manager1', 'manager1@dominova.com', 'password123',
            first_name='Max', last_name='Manager', role='manager',
        )
        emp1 = User.objects.create_user(
            'emp1', 'emp1@dominova.com', 'password123',
            first_name='Eve', last_name='Employee', role='employee', manager=manager,
        )
        emp2 = User.objects.create_user(
            'emp2', 'emp2@dominova.com', 'password123',
            first_name='Ivan', last_name='Intern', role='employee', manager=manager,
        )

        project = Project.objects.create(
            name='Website Redesign', description='Revamp the marketing site for the new brand.',
            manager=manager, priority='high', health='on_track', status='active',
            start_date=datetime.date.today() - datetime.timedelta(days=5),
            deadline=datetime.date.today() + datetime.timedelta(days=14),
        )
        project.team.set([emp1, emp2])

        t1 = Task.objects.create(
            title='Design homepage hero section', project=project, assignee=emp1, created_by=manager,
            priority='high', status='in_progress', due_date=datetime.date.today(),
            estimated_effort_hours=6,
        )
        ChecklistItem.objects.create(task=t1, text='Wireframe', is_done=True, order=0)
        ChecklistItem.objects.create(task=t1, text='High-fidelity mockup', order=1)

        Task.objects.create(
            title='Fix mobile navigation bug', project=project, assignee=emp2, created_by=manager,
            priority='urgent', status='blocked', blocked_reason='Waiting on design assets',
            due_date=datetime.date.today() - datetime.timedelta(days=1),
        )
        Task.objects.create(
            title='Write launch announcement copy', project=project, assignee=emp1, created_by=manager,
            priority='medium', status='todo', due_date=datetime.date.today() + datetime.timedelta(days=3),
        )

        self.stdout.write(self.style.SUCCESS(
            "Demo data created.\n"
            "Log in at /accounts/login/ with:\n"
            "  founder / password123\n"
            "  manager1 / password123\n"
            "  emp1 / password123\n"
            "  emp2 / password123"
        ))
