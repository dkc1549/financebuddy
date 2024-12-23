from django.urls import path
from . import views

app_name = "users"

urlpatterns = [
    path('profile/', views.user_profile, name='profile'),
    path('update-profile/', views.update_profile, name='update_profile'),
    path('change-password/', views.change_password, name='change_password'),
    path('login_user', views.login_user, name="login"),
    path('register_user', views.register_user, name="signup"),
    path('logout_user', views.logout_user, name="logout"),
]
