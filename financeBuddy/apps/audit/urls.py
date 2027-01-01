from django.urls import path
from . import views

app_name = 'audit'

urlpatterns = [
    # path('logs/', views.audit_log_list, name='audit_log_list'),
    path('', views.audit_log_list, name='index'),
    path('details/<int:log_id>/', views.audit_log_details, name='audit_log_details'),
]
