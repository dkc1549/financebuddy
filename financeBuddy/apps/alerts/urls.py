from django.urls import path

from . import views

app_name = 'alerts'

urlpatterns = [
    path('', views.alert_list, name='index'),
    path('list/', views.alert_list, name='alert_list'),
    path('bulk-actions/', views.bulk_alert_actions, name='bulk_alert_actions'),
    path('resolve/<int:alert_id>/', views.resolve_alert, name='resolve_alert'),
    path('<int:pk>/', views.alert_detail, name='detail'),
    path('<int:pk>/manage/', views.manage_alert, name='manage_alert'),
    path('<int:pk>/mark-read/', views.mark_alert_read, name='mark_alert_read'),
    path('<int:pk>/delete/', views.delete_alert, name='delete_alert'),
]
