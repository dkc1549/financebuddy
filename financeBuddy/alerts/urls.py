from django.urls import path
from . import views

app_name = 'alerts'

urlpatterns = [
    path('list/', views.alert_list, name='alert_list'),
    path('resolve/<int:alert_id>/', views.resolve_alert, name='resolve_alert'),
]
