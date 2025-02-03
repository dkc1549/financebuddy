from django.urls import path
from . import views

app_name = 'alerts'

urlpatterns = [
    path('', views.alert_list, name='index'),  # List alerts
    path('<int:pk>/', views.alert_detail, name='detail'),  # View/update/delete alert
    path('resolve/<int:alert_id>/', views.resolve_alert, name='resolve_alert'),
    path('alerts/<int:pk>/mark-read/', views.mark_alert_read, name='mark_alert_read'),
    path('alerts/<int:pk>/delete/', views.delete_alert, name='delete_alert'),
]
