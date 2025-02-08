from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from finance.models import Expense, Income, ExpenseCategory, IncomeCategory
from django.db.models import Sum
from django.utils.timezone import now
import json
from decimal import Decimal

# Create your views here.

@login_required
def overview(request):
    # Mock data for the dashboard; replace with real analytics
    # Get total expenses and income from the database
    total_expense = Expense.objects.filter(user=request.user).aggregate(total=Sum('amount'))['total'] or 0
    total_income = Income.objects.filter(user=request.user).aggregate(total=Sum('amount'))['total'] or 0
    
    
    # analytics = {
    #     'total_income': 5000,
    #     'total_expenses': 3000,
    #     'savings': 2000,
    # }
    # return render(request, 'dashboard/index.html', analytics)

    user = request.user
    current_month = now().month
    current_year = now().year

    # Calculate total income and expenses
    income_records = Income.objects.filter(user=user, date__month=current_month, date__year=current_year)
    expense_records = Expense.objects.filter(user=user, date__month=current_month, date__year=current_year)

    total_income = income_records.aggregate(total=Sum('amount'))['total'] or Decimal(0)
    total_expenses = expense_records.aggregate(total=Sum('amount'))['total'] or Decimal(0)
    savings = total_income - total_expenses
    
    # Convert Decimal to float
    total_income = float(total_income)
    total_expenses = float(total_expenses)
    savings = float(savings)

    # Monthly Income & Expenses Trend Data
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    monthly_income = [float(Income.objects.filter(user=user, date__month=i).aggregate(total=Sum('amount'))['total'] or 0) for i in range(1, 13)]
    monthly_expenses = [float(Expense.objects.filter(user=user, date__month=i).aggregate(total=Sum('amount'))['total'] or 0) for i in range(1, 13)]

    # Expense Distribution by Category
    expense_categories = ExpenseCategory.objects.all()
    expense_category_labels = [category.category_name for category in expense_categories]
    expense_category_totals = [float(Expense.objects.filter(user=user, category=category).aggregate(total=Sum('amount'))['total'] or 0) for category in expense_categories]

    # Income Distribution by Category
    income_categories = IncomeCategory.objects.all()
    income_category_labels = [category.category_name for category in income_categories]
    income_category_totals = [float(Income.objects.filter(user=user, category=category).aggregate(total=Sum('amount'))['total'] or 0) for category in income_categories]

    # Budget Progress Calculation
    budget_limit = 50000  # Example limit (change this as needed)
    budget_usage = (total_expenses / budget_limit) * 100 if budget_limit else 0


    context = {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "savings": savings,
        "months": json.dumps(months),
        "monthly_income": json.dumps(monthly_income),
        "monthly_expenses": json.dumps(monthly_expenses),
        "expense_category_labels": json.dumps(expense_category_labels),
        "expense_category_totals": json.dumps(expense_category_totals),
        "income_category_labels": json.dumps(income_category_labels),
        "income_category_totals": json.dumps(income_category_totals),
        "budget_usage": budget_usage,
    }
    return render(request, "dashboard/index.html", context)
   
   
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
