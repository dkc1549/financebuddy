from django.urls import path, include
from . import views
from .views import submit_message

urlpatterns = [
    path('', views.landing_page, name='home'),
    path('submit-message/', submit_message, name='submit_message'),
]