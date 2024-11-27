from django.urls import path
from . import views

app_name = "users"

urlpatterns = [
    path('profile/', views.user_profile, name='user_profile'),
    path('update-profile/', views.update_profile, name='update_profile'),
    path('change-password/', views.change_password, name='change_password'),
]
