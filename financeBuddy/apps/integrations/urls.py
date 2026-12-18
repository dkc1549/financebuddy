from django.urls import path
from . import views

app_name = 'integrations'

urlpatterns = [
    path('list/', views.integration_list, name='integration_list'),
    path('connect/', views.connect_integration, name='connect_integration'),
    path('disconnect/<int:integration_id>/', views.disconnect_integration, name='disconnect_integration'),
    
]
