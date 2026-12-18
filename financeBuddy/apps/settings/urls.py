from django.urls import path
from . import views

app_name = 'settings'

urlpatterns = [
    path('user-settings/', views.user_settings, name='user_settings'),
    path('update-settings/', views.update_settings, name='update_settings'),
]
