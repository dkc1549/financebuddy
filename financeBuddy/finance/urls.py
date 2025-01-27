from django.urls import path
from . import views

app_name = 'finance'

urlpatterns = [
    # Income URLs
    path('income/', views.income_list, name='income_list'),
    path('income/add/', views.add_income, name='add_income'),
    path('income/<int:pk>/edit/', views.edit_income, name='edit_income'),
    path('income/<int:pk>/delete/', views.delete_income, name='delete_income'),

    # Expense URLs
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/add/', views.add_expense, name='add_expense'),
    # path('expenses/<int:pk>/', views.expense_detail, name='expense_detail'),
    path('expenses/<int:pk>/edit/', views.edit_expense, name='edit_expense'),
    path('expenses/<int:pk>/delete/', views.delete_expense, name='delete_expense'),

    # Monthly Limit URLs
    path('monthly-limits/', views.monthly_limit_list, name='monthly_limit_list'),
    path('monthly-limits/add/', views.add_monthly_limit, name='add_monthly_limit'),
    path('monthly-limits/<int:pk>/edit/', views.edit_monthly_limit, name='edit_monthly_limit'),
    path('monthly-limits/<int:pk>/delete/', views.delete_monthly_limit, name='delete_monthly_limit'),

    # Category URLs
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.add_category, name='add_category'),
    path('categories/<int:pk>/edit/', views.edit_category, name='edit_category'),
    path('categories/<int:pk>/delete/', views.delete_category, name='delete_category'),
]
