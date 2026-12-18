import json
from datetime import date
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.db.models.functions import ExtractMonth, TruncMonth
from django.shortcuts import render
from django.utils import timezone

from apps.finance.models import Expense, Income, MonthlyLimit

EXPENSE_COLORS = ['#e74a3b', '#4e73df', '#36b9cc', '#1cc88a', '#f6c23e', '#858796']
INCOME_COLORS = ['#2e59d9', '#17a673', '#2c9faf', '#fd7e14', '#e83e8c', '#6f42c1']


@login_required
def overview(request):
    user = request.user
    today = timezone.localdate()
    current_year = today.year
    current_month = today.month
    current_month_name = today.strftime('%B')

    monthly_limit = MonthlyLimit.objects.filter(
        user=user,
        month_year__year=current_year,
        month_year__month=current_month,
    ).values_list('monthly_limit', flat=True).first()
    monthly_limit = Decimal(monthly_limit) if monthly_limit is not None else Decimal('0')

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

    month_labels = []
    monthly_income = [0.0] * 12
    monthly_expenses = [0.0] * 12
    income_by_month = {item['month'].month: item['total'] or 0 for item in income_trends}
    expense_by_month = {item['month'].month: item['total'] or 0 for item in expense_trends}

    for month_num in range(1, 13):
        month_labels.append(date(current_year, month_num, 1).strftime('%b'))
        monthly_income[month_num - 1] = float(income_by_month.get(month_num, 0))
        monthly_expenses[month_num - 1] = float(expense_by_month.get(month_num, 0))

    monthly_budget_data = (
        MonthlyLimit.objects.filter(user=user, month_year__year=current_year)
        .annotate(month=ExtractMonth('month_year'))
        .values('month', 'monthly_limit')
    )
    monthly_budgets = [0.0] * 12
    for budget in monthly_budget_data:
        monthly_budgets[budget['month'] - 1] = float(budget['monthly_limit'])

    current_month_filters = {'user': user, 'date__year': current_year, 'date__month': current_month}
    current_income = Income.objects.filter(**current_month_filters).aggregate(total=Sum('amount'))['total'] or Decimal('0')
    current_expenses = Expense.objects.filter(**current_month_filters).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    expense_categories = (
        Expense.objects.filter(**current_month_filters)
        .values('category__category_name')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )
    income_categories = (
        Income.objects.filter(**current_month_filters)
        .values('category__category_name')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    budget_usage = float(current_expenses / monthly_limit * 100) if monthly_limit else 0.0
    budget_progress = min(budget_usage, 100.0)
    budget_remaining = monthly_limit - current_expenses
    over_budget = max(current_expenses - monthly_limit, Decimal('0'))

    expense_category_labels = [c['category__category_name'] or 'Uncategorized' for c in expense_categories]
    income_category_labels = [c['category__category_name'] or 'Uncategorized' for c in income_categories]

    context = {
        'total_income': current_income,
        'total_expenses': current_expenses,
        'savings': current_income - current_expenses,
        'month_labels': json.dumps(month_labels),
        'monthly_income': monthly_income,
        'monthly_expenses': monthly_expenses,
        'monthly_budgets': monthly_budgets,
        'expense_category_labels': json.dumps(expense_category_labels),
        'expense_category_totals': [float(c['total'] or 0) for c in expense_categories],
        'income_category_labels': json.dumps(income_category_labels),
        'income_category_totals': [float(c['total'] or 0) for c in income_categories],
        'monthly_budget': monthly_limit,
        'budget_usage': budget_usage,
        'budget_progress': budget_progress,
        'budget_remaining': budget_remaining,
        'over_budget': over_budget,
        'current_month_name': current_month_name,
        'current_year': current_year,
        'expense_categories': [
            (label, EXPENSE_COLORS[index % len(EXPENSE_COLORS)])
            for index, label in enumerate(expense_category_labels)
        ],
        'income_categories': [
            (label, INCOME_COLORS[index % len(INCOME_COLORS)])
            for index, label in enumerate(income_category_labels)
        ],
    }
    return render(request, 'dashboard/index.html', context)


@login_required
def expense_analysis(request):
    user = request.user
    year = timezone.localdate().year
    categories = (
        Expense.objects.filter(user=user, date__year=year)
        .values('category__category_name')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )
    total = sum((item['total'] or Decimal('0')) for item in categories)
    return render(request, 'dashboard/expense_analysis.html', {
        'year': year,
        'categories': categories,
        'total': total,
        'breadcrumbs': [{'name': 'Expense Analysis', 'url': request.path}],
    })


@login_required
def income_analysis(request):
    user = request.user
    year = timezone.localdate().year
    categories = (
        Income.objects.filter(user=user, date__year=year)
        .values('category__category_name')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )
    total = sum((item['total'] or Decimal('0')) for item in categories)
    return render(request, 'dashboard/income_analysis.html', {
        'year': year,
        'categories': categories,
        'total': total,
        'breadcrumbs': [{'name': 'Income Analysis', 'url': request.path}],
    })
