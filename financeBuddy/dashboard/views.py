from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from finance.models import Expense, Income
from django.db.models import Sum

# Create your views here.

@login_required
def overview(request):
    # Mock data for the dashboard; replace with real analytics
    # Get total expenses and income from the database
    total_expense = Expense.objects.filter(user=request.user).aggregate(total=Sum('amount'))['total'] or 0
    total_income = Income.objects.filter(user=request.user).aggregate(total=Sum('amount'))['total'] or 0
    
    
    analytics = {
        'total_income': 5000,
        'total_expenses': 3000,
        'savings': 2000,
    }
    return render(request, 'dashboard/index.html', analytics)
   
   
@login_required
def expense_analysis(request):
    # Mock data for expense analysis
    analysis = {'categories': ['Food', 'Rent', 'Utilities'], 'spending': [1000, 1200, 800]}
    return render(request, 'dashboard/expense_analysis.html', {'analysis': analysis})

@login_required
def income_analysis(request):
    # Mock data for income analysis
    analysis = {'sources': ['Salary', 'Investments'], 'income': [4000, 1000]}
    return render(request, 'dashboard/income_analysis.html', {'analysis': analysis})
