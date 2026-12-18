from django.urls import path
from . import views

app_name = 'logs'

urlpatterns = [
    path('activity/', views.activity_log, name='index'),
    path('delete-log/<int:log_id>/', views.delete_log, name='delete_log'),
]
