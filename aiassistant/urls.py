from django.urls import path
from . import views

app_name = 'aiassistant'

urlpatterns = [
    path('', views.assistant, name='assistant'),
]
