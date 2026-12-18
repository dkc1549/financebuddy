from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('list/', views.notification_list, name='index'),
    path('mark-read/<int:notification_id>/', views.mark_as_read, name='mark_as_read'),
    path('notifications/', views.notification_list, name='notification_list'),
]
