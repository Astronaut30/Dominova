from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.reports_home, name='home'),
    path('export/tasks/', views.export_tasks, name='export_tasks'),
    path('export/attendance/', views.export_attendance, name='export_attendance'),
    path('export/projects/', views.export_projects, name='export_projects'),
    path('export/productivity/', views.export_productivity, name='export_productivity'),
]
