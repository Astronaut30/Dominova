<<<<<<< HEAD
# Dominova Work Operating System

A Django implementation of the Dominova PRD: a simple internal work OS where
every employee always has assigned work, managers see blockers immediately,
and the founder understands company health in under 30 seconds.

## Project structure

```
dominova/
├── accounts/        Custom User model (Founder/Manager/Employee roles), login/signup,
│                     profile, daily check-in/out attendance
├── projects/         Project, Milestone, attachments, comments
├── tasks/            Task (the heart of the system) — checklist, effort,
│                     status history, comments, attachments
├── team/              People list with availability + workload
├── dashboard/         Role-specific home screen (founder / manager / employee)
├── aiassistant/       Rule-based AI engine answering the PRD's practical questions
├── notifications/     In-app notifications, auto-created via Django signals
├── reports/           Excel export (tasks, attendance, projects, productivity)
└── templates/base.html  Shared layout (Bootstrap 5, navbar, notification bell)
```

## How each PRD requirement maps to code

| PRD requirement | Where it lives |
|---|---|
| 3 roles: Founder, Manager, Employee | `accounts.models.User.Role` |
| 6 primary areas | one Django app each (dashboard, projects, tasks, team, aiassistant, accounts=profile) |
| Founder dashboard, everything in one view | `dashboard.views.founder_dashboard` + `dashboard/founder.html` |
| Tasks: title, description, assignee, priority, due date, checklist, attachments, comments, status, estimated/actual effort, completion history | `tasks.models.Task`, `ChecklistItem`, `TaskAttachment`, `TaskComment`, `TaskStatusHistory` |
| "Today's Tasks first" for employees | `tasks.views.today_tasks`, wired as the `Tasks` nav link and the employee dashboard |
| AI Assistant questions (who has no work, who's overloaded, at-risk projects, summaries, weekly report, redistribution) | `aiassistant/engine.py` — rule-based, no API key needed |
| Notifications (assignment, deadlines, blocked, review, announcements) | `notifications.models.Notification` + `tasks/signals.py` |
| Reports & Excel export, filterable by employee/project/date | `reports/views.py` using `openpyxl` |
| Role-based screens, mobile-friendly | Bootstrap 5 responsive layout, view-level querysets scoped by role |

## Setup

```bash
cd dominova
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_demo      # optional: creates demo founder/manager/employees + a project
python manage.py runserver
```

Open http://127.0.0.1:8000/ — it redirects to the dashboard, which redirects
to login if you're not authenticated.

### Demo logins (after `seed_demo`)

| Username | Password | Role |
|---|---|---|
| founder | password123 | Founder (also a Django superuser — try `/admin/`) |
| manager1 | password123 | Manager |
| emp1 | password123 | Employee |
| emp2 | password123 | Employee/Intern |

If you'd rather start from scratch, skip `seed_demo` and instead run
`python manage.py createsuperuser`, then create more users either through
`/accounts/signup/` or the Django admin at `/admin/`.

## Key workflows to try

1. **Log in as `emp1`.** You land on the employee dashboard, then click
   "Tasks" to see Today's Tasks — update a task's status inline.
2. **Log in as `manager1`.** See your project's blocked tasks and team
   workload on the manager dashboard. Create a new project or task.
3. **Log in as `founder`.** The founder dashboard shows every metric from
   the PRD (employees working, without work, blocked, active projects,
   completed today, overdue, alerts) without further navigation.
4. **AI Assistant** (`/assistant/`): ask "Who is overloaded?" or click one
   of the suggested questions — answers come straight from the database.
5. **Reports** (`/reports/`, founder/manager only): export tasks,
   attendance, projects, or productivity to Excel, with filters.

## Extending this further

- **Real-time notifications**: swap the polling navbar badge for Django
  Channels + WebSockets if you want live updates instead of per-page-load.
- **Smarter AI Assistant**: `aiassistant/engine.py` is deliberately
  rule-based so it works with zero configuration. To upgrade it to a real
  LLM for free-text answers beyond the PRD's canned questions, call the
  Anthropic API from `_fallback_answer()`, passing it the same querysets
  this module already builds as context.
- **Mobile app / PWA**: the UI is responsive Bootstrap; wrapping it as a
  PWA (manifest + service worker) would satisfy "mobile-friendly" more
  fully than responsive web alone.
- **Production deployment**: set `DEBUG=False`, a real `SECRET_KEY` (env
  var, not committed), a real `ALLOWED_HOSTS`, switch `DATABASES` to
  Postgres, and serve static files via WhiteNoise or a CDN.
- **Permissions**: current role checks are done in views for clarity; for
  a larger team, move to Django's `Permission`/`Group` framework or a
  library like `django-guardian` for object-level permissions.

## Notes on design choices

- **Task-centric, not project-centric**: per the PRD ("Tasks are the heart
  of the system"), the Today's Tasks view is the default landing screen
  for employees, not a project list.
- **Health/priority as explicit fields, not computed**: `Project.health`
  is set by the manager (on_track/at_risk/blocked) rather than inferred,
  since the PRD wants managers to make that call — but `progress` and
  `is_overdue` are computed properties from task data, since those should
  always be accurate and not manually maintained.
- **Excel over CSV**: PRD explicitly asks for Excel export, so
  `openpyxl` is used to produce real `.xlsx` files, not CSV.
=======
# Dominova-project
>>>>>>> 18c99167ba32cda4a72b07b17b4060cafb0aec44
