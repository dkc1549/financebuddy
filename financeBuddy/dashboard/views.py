from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from finance.models import Expense, Income, ExpenseCategory, IncomeCategory, MonthlyLimit
from django.db.models import Sum
from django.utils.timezone import now
from django.utils import timezone
import json
from decimal import Decimal
from django.db.models.functions import ExtractMonth
from django.db.models.functions import TruncMonth
from datetime import date

# Create your views here.

@login_required
def overview(request):
    user = request.user
    today = timezone.now().date()
    current_year = today.year
    current_month = today.month
    current_month_name = today.strftime('%B')
    
    # Get current month's budget
    try:
        monthly_limit = MonthlyLimit.objects.get(
            user=user,
            month_year__year=current_year,
            month_year__month=current_month
        ).monthly_limit
    except MonthlyLimit.DoesNotExist:
        monthly_limit = 0

    # Ensure monthly_limit is Decimal
    monthly_limit = Decimal(monthly_limit) if monthly_limit else Decimal(0)

    # Monthly trends using TruncMonth
    income_trends = (
        Income.objects.filter(user=user, date__year=current_year)
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )
    
    expense_trends = (
        Expense.objects.filter(user=user, date__year=current_year)
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )

    # Initialize monthly data
    month_labels = []
    monthly_income = [0.0] * 12
    monthly_expenses = [0.0] * 12
    
    for month_num in range(1, 13):
        month_date = date(current_year, month_num, 1)
        month_labels.append(month_date.strftime('%b'))
        
        # Find matching income
        income_match = next((i for i in income_trends if i['month'].month == month_num), None)
        if income_match:
            monthly_income[month_num-1] = float(income_match['total'] or 0)
        
        # Find matching expense
        expense_match = next((e for e in expense_trends if e['month'].month == month_num), None)
        if expense_match:
            monthly_expenses[month_num-1] = float(expense_match['total'] or 0)

    # Get monthly budgets for the year
    monthly_budget_data = (
        MonthlyLimit.objects.filter(user=user, month_year__year=current_year)
        .annotate(month=ExtractMonth('month_year'))
        .values('month', 'monthly_limit')
    )
    
    monthly_budgets = [0.0] * 12
    for budget in monthly_budget_data:
        monthly_budgets[budget['month']-1] = float(budget['monthly_limit'])

    # Category breakdowns using aggregation
    expense_categories = (
        Expense.objects.filter(user=user, date__year=current_year, date__month=current_month)
        .values('category__category_name')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )
    
    income_categories = (
        Income.objects.filter(user=user, date__year=current_year, date__month=current_month)
        .values('category__category_name')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )
    
    # Calculate budget usage safely
    budget_usage = (Decimal(sum(monthly_expenses)) / monthly_limit * 100) if monthly_limit else Decimal(0)
    budget_usage = min(budget_usage, Decimal(100))  # Ensure max is 100%

    colors = {
    'expense': ['#e74a3b', '#4e73df', '#36b9cc', '#1cc88a', '#f6c23e', '#858796'],
    'income': ['#2e59d9', '#17a673', '#2c9faf', '#fd7e14', '#e83e8c', '#6f42c1'] 
    }
    
    expense_colors = ['#e74a3b', '#4e73df', '#36b9cc', '#1cc88a', '#f6c23e', '#858796']
    income_colors = ['#2e59d9', '#17a673', '#2c9faf', '#fd7e14', '#e83e8c', '#6f42c1']
    
    # Pair categories with colors
    expense_categories_with_colors = list(zip(
        [c['category__category_name'] for c in expense_categories],
        expense_colors
    ))

    income_categories_with_colors = list(zip(
        [c['category__category_name'] for c in income_categories],
        income_colors
    ))
    
    # Prepare context
    context = {
        'total_income': sum(monthly_income),
        'total_expenses': sum(monthly_expenses),
        'savings': sum(monthly_income) - sum(monthly_expenses),
        'month_labels': json.dumps(month_labels),
        'monthly_income': monthly_income,
        'monthly_expenses': monthly_expenses,
        'monthly_budgets': monthly_budgets,
        'expense_category_labels': json.dumps([c['category__category_name'] for c in expense_categories]),
        'expense_category_totals': [float(c['total'] or 0) for c in expense_categories],
        'income_category_labels': json.dumps([c['category__category_name'] for c in income_categories]),
        'income_category_totals': [float(c['total'] or 0) for c in income_categories],
        'monthly_budget': monthly_limit,
        'budget_usage': float(budget_usage),
        'current_month_name': current_month_name,
        'current_year': current_year,
        'budget_remaining': sum(monthly_income or [0]) - sum(monthly_expenses or [0]),
        'expense_categories': zip(
        [c['category__category_name'] for c in expense_categories],
        colors['expense']
        ),
        'income_categories': zip(
            [c['category__category_name'] for c in income_categories],
            colors['income']
        ),
        'expense_categories': expense_categories_with_colors,
        'income_categories': income_categories_with_colors,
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
