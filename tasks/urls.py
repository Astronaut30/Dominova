from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('', views.today_tasks, name='today'),
    path('board/', views.task_board, name='board'),
    path('new/', views.task_create, name='create'),
    path('<int:pk>/', views.task_detail, name='detail'),
    path('<int:pk>/edit/', views.task_edit, name='edit'),
    path('<int:pk>/quick-update/', views.task_quick_update, name='quick_update'),
    path('checklist/<int:item_id>/toggle/', views.checklist_toggle, name='checklist_toggle'),
]
