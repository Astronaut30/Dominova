from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.DominovaLoginView.as_view(), name='login'),
    path('logout/', views.DominovaLogoutView.as_view(), name='logout'),
    path('signup/', views.signup, name='signup'),
    path('profile/', views.profile, name='profile'),
    path('checkin/', views.checkin, name='checkin'),
    path('checkout/', views.checkout, name='checkout'),
]
