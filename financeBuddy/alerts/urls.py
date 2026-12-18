from django.urls import path
from . import views

app_name = 'alerts'

urlpatterns = [
    path('', views.alert_list, name='index'),  # List alerts
    path('<int:pk>/', views.alert_detail, name='detail'),  # View/update/delete alert
    path('resolve/<int:alert_id>/', views.resolve_alert, name='resolve_alert'),
    path('alerts/', views.alert_list, name='alert_list'),
    path('alerts/manage/<int:pk>/', views.manage_alert, name='manage_alert'),
    path('alerts/bulk-actions/', views.bulk_alert_actions, name='bulk_alert_actions'),
]
