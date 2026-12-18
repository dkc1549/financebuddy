from datetime import datetime
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Expense, ExpenseCategory, Income, IncomeCategory, MonthlyLimit


def _parse_amount(value):
    """Return a finite, positive Decimal or None when the input is invalid."""
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return None
    if not amount.is_finite() or amount <= 0:
        return None
    return amount


# ---------------------------------------------------------------------------
# Income
# ---------------------------------------------------------------------------
@login_required
def income_list(request):
    incomes = Income.objects.filter(user=request.user).select_related('category').order_by('-date', '-created_at')
    breadcrumbs = [{'name': 'Incomes', 'url': reverse('finance:income_list')}]
    return render(request, 'finance/income_list.html', {
        'incomes': incomes,
        'breadcrumbs': breadcrumbs,
    })


@login_required
def add_income(request):
    categories = IncomeCategory.objects.all().order_by('category_name')

    if request.method == 'POST':
        amount = _parse_amount(request.POST.get('amount'))
        category_name = request.POST.get('category', '').strip()
        description = request.POST.get('description', '').strip()

        if not category_name or not amount:
            messages.error(request, 'A category and a valid amount greater than zero are required.')
            return redirect('finance:add_income')

        category, _ = IncomeCategory.objects.get_or_create(category_name=category_name)
        Income.objects.create(
            user=request.user,
            amount=amount,
            category=category,
            description=description or None,
        )
        messages.success(request, 'Income added successfully.')
        return redirect('finance:income_list')

    breadcrumbs = [
        {'name': 'Incomes', 'url': reverse('finance:income_list')},
        {'name': 'Add Income', 'url': request.path},
    ]
    return render(request, 'finance/add_income.html', {
        'categories': categories,
        'breadcrumbs': breadcrumbs,
    })


@login_required
def edit_income(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)

    if request.method == 'POST':
        amount = _parse_amount(request.POST.get('amount'))
        category_name = request.POST.get('category', '').strip()
        description = request.POST.get('description', '').strip()

        if not category_name or not amount:
            messages.error(request, 'A category and a valid amount greater than zero are required.')
            return redirect('finance:edit_income', pk=pk)

        category, _ = IncomeCategory.objects.get_or_create(category_name=category_name)
        income.amount = amount
        income.category = category
        income.description = description or None
        income.save()
        messages.success(request, 'Income updated successfully.')
        return redirect('finance:income_list')

    breadcrumbs = [
        {'name': 'Incomes', 'url': reverse('finance:income_list')},
        {'name': 'Edit Income', 'url': request.path},
    ]
    return render(request, 'finance/edit_income.html', {
        'income': income,
        'categories': IncomeCategory.objects.all().order_by('category_name'),
        'breadcrumbs': breadcrumbs,
    })


@require_POST
@login_required
def delete_income(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)
    income.delete()
    messages.success(request, 'Income deleted successfully.')
    return redirect('finance:income_list')


# ---------------------------------------------------------------------------
# Expenses
# ---------------------------------------------------------------------------
@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user).select_related('category').order_by('-date', '-created_at')
    breadcrumbs = [{'name': 'Expenses', 'url': reverse('finance:expense_list')}]
    return render(request, 'finance/expense_list.html', {
        'expenses': expenses,
        'breadcrumbs': breadcrumbs,
    })


@login_required
def add_expense(request):
    categories = ExpenseCategory.objects.all().order_by('category_name')

    if request.method == 'POST':
        amount = _parse_amount(request.POST.get('amount'))
        category_name = request.POST.get('category', '').strip()
        description = request.POST.get('description', '').strip()
        is_emergency = request.POST.get('is_emergency') in ('on', 'true', '1')

        if not category_name or not amount:
            messages.error(request, 'A category and a valid amount greater than zero are required.')
            return redirect('finance:add_expense')

        category, _ = ExpenseCategory.objects.get_or_create(category_name=category_name)
        Expense.objects.create(
            user=request.user,
            amount=amount,
            category=category,
            description=description or None,
            is_emergency=is_emergency,
        )
        messages.success(request, 'Expense added successfully.')
        return redirect('finance:expense_list')

    breadcrumbs = [
        {'name': 'Expenses', 'url': reverse('finance:expense_list')},
        {'name': 'Add Expense', 'url': request.path},
    ]
    return render(request, 'finance/add_expense.html', {
        'categories': categories,
        'breadcrumbs': breadcrumbs,
    })


@login_required
def edit_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)

    if request.method == 'POST':
        amount = _parse_amount(request.POST.get('amount'))
        category_name = request.POST.get('category', '').strip()
        description = request.POST.get('description', '').strip()
        is_emergency = request.POST.get('is_emergency') in ('on', 'true', '1')

        if not category_name or not amount:
            messages.error(request, 'A category and a valid amount greater than zero are required.')
            return redirect('finance:edit_expense', pk=pk)

        category, _ = ExpenseCategory.objects.get_or_create(category_name=category_name)
        expense.amount = amount
        expense.category = category
        expense.description = description or None
        expense.is_emergency = is_emergency
        expense.save()
        messages.success(request, 'Expense updated successfully.')
        return redirect('finance:expense_list')

    breadcrumbs = [
        {'name': 'Expenses', 'url': reverse('finance:expense_list')},
        {'name': 'Edit Expense', 'url': request.path},
    ]
    return render(request, 'finance/edit_expense.html', {
        'expense': expense,
        'categories': ExpenseCategory.objects.all().order_by('category_name'),
        'breadcrumbs': breadcrumbs,
    })


@require_POST
@login_required
def delete_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    expense.delete()
    messages.success(request, 'Expense deleted successfully.')
    return redirect('finance:expense_list')


# ---------------------------------------------------------------------------
# Monthly limits
# ---------------------------------------------------------------------------
@login_required
def monthly_limit_list(request):
    limits = MonthlyLimit.objects.filter(user=request.user).order_by('-month_year')
    breadcrumbs = [{'name': 'Monthly Limits', 'url': reverse('finance:monthly_limit_list')}]
    return render(request, 'finance/monthly_limit_list.html', {
        'limits': limits,
        'breadcrumbs': breadcrumbs,
    })


def _parse_month_year(value):
    try:
        return datetime.strptime(value, '%Y-%m').date().replace(day=1)
    except (TypeError, ValueError):
        return None


@login_required
def add_monthly_limit(request):
    if request.method == 'POST':
        month_year = _parse_month_year(request.POST.get('month_year'))
        monthly_limit = _parse_amount(request.POST.get('monthly_limit'))

        if not month_year or not monthly_limit:
            messages.error(request, 'Please provide a valid month and a limit greater than zero.')
            return redirect('finance:add_monthly_limit')

        if MonthlyLimit.objects.filter(user=request.user, month_year=month_year).exists():
            messages.error(request, 'You have already set a limit for this month.')
            return redirect('finance:add_monthly_limit')

        MonthlyLimit.objects.create(
            user=request.user,
            month_year=month_year,
            monthly_limit=monthly_limit,
        )
        messages.success(request, 'Monthly limit added successfully!')
        return redirect('finance:monthly_limit_list')

    breadcrumbs = [
        {'name': 'Monthly Limits', 'url': reverse('finance:monthly_limit_list')},
        {'name': 'Add Monthly Limit', 'url': request.path},
    ]
    return render(request, 'finance/monthly_limit_form.html', {
        'title': 'Add Monthly Limit',
        'breadcrumbs': breadcrumbs,
    })


@login_required
def edit_monthly_limit(request, pk):
    limit = get_object_or_404(MonthlyLimit, pk=pk, user=request.user)

    if request.method == 'POST':
        month_year = _parse_month_year(request.POST.get('month_year'))
        monthly_limit = _parse_amount(request.POST.get('monthly_limit'))

        if not month_year or not monthly_limit:
            messages.error(request, 'Please provide a valid month and a limit greater than zero.')
            return redirect('finance:edit_monthly_limit', pk=pk)

        if MonthlyLimit.objects.filter(
            user=request.user, month_year=month_year
        ).exclude(pk=pk).exists():
            messages.error(request, 'You have already set a limit for this month.')
            return redirect('finance:edit_monthly_limit', pk=pk)

        limit.month_year = month_year
        limit.monthly_limit = monthly_limit
        limit.save()
        messages.success(request, 'Monthly limit updated successfully!')
        return redirect('finance:monthly_limit_list')

    breadcrumbs = [
        {'name': 'Monthly Limits', 'url': reverse('finance:monthly_limit_list')},
        {'name': 'Edit Monthly Limit', 'url': request.path},
    ]
    return render(request, 'finance/monthly_limit_form.html', {
        'title': 'Edit Monthly Limit',
        'limit': limit,
        'breadcrumbs': breadcrumbs,
    })


@require_POST
@login_required
def delete_monthly_limit(request, pk):
    limit = get_object_or_404(MonthlyLimit, pk=pk, user=request.user)
    limit.delete()
    messages.success(request, 'Monthly limit deleted successfully!')
    return redirect('finance:monthly_limit_list')


# ---------------------------------------------------------------------------
# Expense categories
# ---------------------------------------------------------------------------
@login_required
def category_list(request):
    categories = ExpenseCategory.objects.all().order_by('category_name')
    breadcrumbs = [{'name': 'Categories', 'url': reverse('finance:category_list')}]
    return render(request, 'finance/category_list.html', {
        'categories': categories,
        'breadcrumbs': breadcrumbs,
    })


@login_required
def add_category(request):
    if request.method == 'POST':
        name = request.POST.get('category_name', '').strip()
        if not name:
            messages.error(request, 'Category name is required.')
        elif ExpenseCategory.objects.filter(category_name__iexact=name).exists():
            messages.error(request, 'Category already exists.')
        else:
            ExpenseCategory.objects.create(category_name=name)
            messages.success(request, 'Category added successfully.')
        return redirect('finance:category_list')

    breadcrumbs = [
        {'name': 'Categories', 'url': reverse('finance:category_list')},
        {'name': 'Add Category', 'url': request.path},
    ]
    return render(request, 'finance/add_category.html', {'breadcrumbs': breadcrumbs})


@login_required
def edit_category(request, pk):
    category = get_object_or_404(ExpenseCategory, pk=pk)

    if request.method == 'POST':
        name = (request.POST.get('category_name') or request.POST.get('name') or '').strip()
        if not name:
            messages.error(request, 'Category name is required.')
        elif ExpenseCategory.objects.filter(category_name__iexact=name).exclude(pk=pk).exists():
            messages.error(request, 'Category name already exists.')
        else:
            category.category_name = name
            category.save()
            messages.success(request, 'Category updated successfully.')
        return redirect('finance:category_list')

    breadcrumbs = [
        {'name': 'Categories', 'url': reverse('finance:category_list')},
        {'name': 'Edit Category', 'url': request.path},
    ]
    return render(request, 'finance/edit_category.html', {
        'category': category,
        'breadcrumbs': breadcrumbs,
    })


@require_POST
@login_required
def delete_category(request, pk):
    category = get_object_or_404(ExpenseCategory, pk=pk)
    if category.expense_set.exists():
        messages.error(request, 'Cannot delete a category that is used by existing expenses.')
    else:
        category.delete()
        messages.success(request, 'Category deleted successfully.')
    return redirect('finance:category_list')


# ---------------------------------------------------------------------------
# Income categories
# ---------------------------------------------------------------------------
@login_required
def income_category_list(request):
    categories = IncomeCategory.objects.all().order_by('category_name')
    breadcrumbs = [{'name': 'Categories', 'url': reverse('finance:income_category_list')}]
    return render(request, 'finance/income_category_list.html', {
        'categories': categories,
        'breadcrumbs': breadcrumbs,
    })


@login_required
def add_income_category(request):
    if request.method == 'POST':
        name = request.POST.get('category_name', '').strip()
        if not name:
            messages.error(request, 'Category name is required.')
        elif IncomeCategory.objects.filter(category_name__iexact=name).exists():
            messages.error(request, 'Category already exists.')
        else:
            IncomeCategory.objects.create(category_name=name)
            messages.success(request, 'Category added successfully.')
        return redirect('finance:income_category_list')

    breadcrumbs = [
        {'name': 'Categories', 'url': reverse('finance:income_category_list')},
        {'name': 'Add Category', 'url': request.path},
    ]
    return render(request, 'finance/add_income_category.html', {'breadcrumbs': breadcrumbs})


@login_required
def edit_income_category(request, pk):
    category = get_object_or_404(IncomeCategory, pk=pk)

    if request.method == 'POST':
        name = (request.POST.get('category_name') or request.POST.get('name') or '').strip()
        if not name:
            messages.error(request, 'Category name is required.')
        elif IncomeCategory.objects.filter(category_name__iexact=name).exclude(pk=pk).exists():
            messages.error(request, 'Category name already exists.')
        else:
            category.category_name = name
            category.save()
            messages.success(request, 'Category updated successfully.')
        return redirect('finance:income_category_list')

    breadcrumbs = [
        {'name': 'Categories', 'url': reverse('finance:income_category_list')},
        {'name': 'Edit Category', 'url': request.path},
    ]
    return render(request, 'finance/edit_income_category.html', {
        'category': category,
        'breadcrumbs': breadcrumbs,
    })


@require_POST
@login_required
def delete_income_category(request, pk):
    category = get_object_or_404(IncomeCategory, pk=pk)
    if category.income_set.exists():
        messages.error(request, 'Cannot delete a category that is used by existing income records.')
    else:
        category.delete()
        messages.success(request, 'Category deleted successfully.')
    return redirect('finance:income_category_list')
