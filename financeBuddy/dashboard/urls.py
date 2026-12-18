from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('overview/', views.overview, name='overview'),
    path('expense-analysis/', views.expense_analysis, name='expense_analysis'),
    path('income-analysis/', views.income_analysis, name='income_analysis'),
]
