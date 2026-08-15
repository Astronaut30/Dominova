from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages
from django.shortcuts import render, redirect
from django.utils import timezone

from .forms import DominovaUserCreationForm, ProfileForm
from .models import AttendanceLog


class DominovaLoginView(LoginView):
    template_name = 'accounts/login.html'


class DominovaLogoutView(LogoutView):
    next_page = 'accounts:login'


def signup(request):
    if request.method == 'POST':
        form = DominovaUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to Dominova, {user.first_name or user.username}!")
            return redirect('dashboard:home')
    else:
        form = DominovaUserCreationForm()
    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user)

    logs = request.user.attendance_logs.all()[:30]
    return render(request, 'accounts/profile.html', {'form': form, 'logs': logs})


@login_required
def checkin(request):
    """One-click daily check-in, creates today's AttendanceLog if missing."""
    log, created = AttendanceLog.objects.get_or_create(
        user=request.user, date=timezone.localdate(),
        defaults={'check_in': timezone.localtime().time()},
    )
    if not created and not log.check_in:
        log.check_in = timezone.localtime().time()
        log.save()
    messages.success(request, "Checked in for today.")
    return redirect('dashboard:home')


@login_required
def checkout(request):
    log = AttendanceLog.objects.filter(user=request.user, date=timezone.localdate()).first()
    if log:
        log.check_out = timezone.localtime().time()
        note = request.POST.get('daily_note', '')
        if note:
            log.daily_note = note
        log.save()
        messages.success(request, "Checked out. Nice work today.")
    return redirect('dashboard:home')
