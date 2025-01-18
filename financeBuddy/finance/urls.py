from django.urls import path
from . import views

app_name = 'finance'

urlpatterns = [
    path('income/', views.income_list, name='income_list'),
    path('income/add/', views.add_income, name='add_income'),
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/add/', views.add_expense, name='add_expense'),
    path('expenses/<int:pk>/', views.expense_detail, name='expense_detail'),
    path('monthly-limits/', views.monthly_limit_list, name='monthly_limit_list'),
    path('categories/', views.category_list, name='category_list'),
]
