from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Income, Expense, MonthlyLimit, ExpenseCategory, IncomeCategory
from datetime import datetime
from django.urls import reverse
import decimal

# Incomes
@login_required
def income_list(request):
    incomes = Income.objects.filter(user=request.user)
    
    breadcrumbs = [{'name': 'Incomes', 'url': reverse('finance:income_list')}]
    
    return render(request, 'finance/income_list.html', {
        'incomes': incomes,
        'breadcrumbs': breadcrumbs
    })

@login_required
def add_income(request):
    categories = IncomeCategory.objects.all()
    
    if request.method == 'POST':
        try:
            amount = request.POST.get('amount')
            category_name = request.POST.get('category', '').strip()
            description = request.POST.get('description', '').strip()

            # Validate required fields
            if not category_name or not amount:
                messages.error(request, 'Category and amount are required.')
                return redirect('finance:add_income')

            # Convert and validate amount
            try:
                amount = decimal.Decimal(amount)
                if amount <= 0:
                    messages.error(request, 'Amount must be greater than zero.')
                    return redirect('finance:add_income')
            except (ValueError, decimal.InvalidOperation):
                messages.error(request, 'Please enter a valid amount.')
                return redirect('finance:add_income')

            # Get or create category
            category, _ = IncomeCategory.objects.get_or_create(
                category_name=category_name
            )

            # Create income record
            Income.objects.create(
                user=request.user,
                amount=amount,
                category=category,
                description=description if description else None
            )

            messages.success(request, 'Income added successfully.')
            return redirect('finance:income_list')

        except Exception as e:
            import traceback
            print(f"Error in add_income: {str(e)}")
            print(traceback.format_exc())
            messages.error(request, f'Error adding income: {str(e)}')
            return redirect('finance:add_income')

    breadcrumbs = [
        {'name': 'Incomes', 'url': reverse('finance:income_list')},
        {'name': 'Add Income', 'url': request.path}
    ]
    
    return render(request, 'finance/add_income.html', {
        'categories': categories,
        'breadcrumbs': breadcrumbs
    })

@login_required
def edit_income(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)
    
    breadcrumbs = [
        {'name': 'Incomes', 'url': reverse('finance:income_list')},
        {'name': 'Edit Income', 'url': request.path}
    ]

    if request.method == 'POST':
        source = request.POST.get('source', '').strip()
        amount = request.POST.get('amount')
        description = request.POST.get('description', '').strip()

        if not source or not amount:
            messages.error(request, 'Source and amount are required.')
            return redirect('finance:edit_income', pk=pk)

        income.source = source
        income.amount = amount
        income.description = description
        income.save()
        messages.success(request, 'Income updated successfully.')

        return redirect('finance:income_list')

    return render(request, 'finance/edit_income.html', {'income': income, 'breadcrumbs': breadcrumbs})


@login_required
def delete_income(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)
    if request.method == 'POST':
        income.delete()
        messages.success(request, 'Income deleted successfully.')
        return redirect('finance:income_list')
    return render(request, 'finance/delete_income.html', {'income': income})


# Expenses
@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user)
    
    breadcrumbs = [{'name': 'Expenses', 'url': reverse('finance:expense_list')}]
    
    return render(request, 'finance/expense_list.html', {
        'expenses': expenses,
        'breadcrumbs': breadcrumbs
    })

@login_required
def add_expense(request):
    categories = ExpenseCategory.objects.all()
    
    if request.method == 'POST':
        try:
            amount = request.POST.get('amount')
            category_name = request.POST.get('category', '').strip()
            description = request.POST.get('description')

            # Validate required fields
            if not amount or not category_name or not description:
                messages.error(request, 'All fields are required.')
                return redirect('finance:add_expense')

            # Convert and validate amount
            try:
                amount = decimal.Decimal(amount)  # or float(amount)
                if amount <= 0:
                    messages.error(request, 'Amount must be greater than zero.')
                    return redirect('finance:add_expense')
            except (ValueError, decimal.InvalidOperation):
                messages.error(request, 'Please enter a valid amount.')
                return redirect('finance:add_expense')

            # Get or create category
            category, _ = ExpenseCategory.objects.get_or_create(
                category_name=category_name
            )

            # Create expense using create() method
            Expense.objects.create(
                user=request.user,
                amount=amount,
                category=category,
                description=description.strip(),
                date=datetime.now()  # Add current date if you have a date field
            )

            messages.success(request, 'Expense added successfully.')
            return redirect('finance:expense_list')

        except Exception as e:
            import traceback
            print(f"Error in add_expense: {str(e)}")
            print(traceback.format_exc())
            messages.error(request, f'Error adding expense: {str(e)}')
            return redirect('finance:add_expense')

    breadcrumbs = [
        {'name': 'Expenses', 'url': reverse('finance:expense_list')},
        {'name': 'Add Expense', 'url': request.path}
    ]
    
    return render(request, 'finance/add_expense.html', {
        'categories': categories, 
        'breadcrumbs': breadcrumbs
    })

@login_required
def edit_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    categories = ExpenseCategory.objects.all()

    if request.method == 'POST':
        try:
            amount = request.POST.get('amount')
            category_name = request.POST.get('category', '').strip()
            description = request.POST.get('description')

            if not amount or not category_name or not description:
                messages.error(request, 'All fields are required.')
                return redirect('finance:edit_expense', pk=pk)

            category, _ = ExpenseCategory.objects.get_or_create(category_name=category_name)
            
            # Update using update() method instead of save()
            Expense.objects.filter(pk=pk, user=request.user).update(
                amount=amount,
                category=category,
                description=description
            )
            
            # Refresh from database to ensure we have the latest data
            expense.refresh_from_db()
            
            messages.success(request, 'Expense updated successfully.')
            return redirect('finance:expense_list')
            
        except Exception as e:
            import traceback
            print(f"Error in edit_expense: {str(e)}")
            print(traceback.format_exc())
            messages.error(request, f'Error updating expense: {str(e)}')
            return redirect('finance:edit_expense', pk=pk)

    breadcrumbs = [
        {'name': 'Expenses', 'url': reverse('finance:expense_list')},
        {'name': 'Edit Expense', 'url': request.path}
    ]
    
    return render(request, 'finance/edit_expense.html', {
        'expense': expense, 
        'categories': categories, 
        'breadcrumbs': breadcrumbs
    })

@login_required
def delete_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        expense.delete()
        messages.success(request, 'Expense deleted successfully.')
        return redirect('finance:expense_list')
    return render(request, 'finance/delete_expense.html', {'expense': expense})


# Monthly limits
@login_required
def monthly_limit_list(request):
    """Display all monthly limits for the logged-in user."""
    limits = MonthlyLimit.objects.filter(user=request.user).order_by('-month_year')
    
    breadcrumbs = [{'name': 'Monthly Limits', 'url': reverse('finance:monthly_limit_list')}]
    
    return render(request, 'finance/monthly_limit_list.html', {'limits': limits, 'breadcrumbs': breadcrumbs})


@login_required
def add_monthly_limit(request):
    """Handle adding a new monthly limit."""
    if request.method == 'POST':
        month_year = request.POST.get('month_year')  # Example: "2025-02"
        monthly_limit = request.POST.get('monthly_limit')

        if not month_year or not monthly_limit:
            messages.error(request, "All fields are required.")
            return redirect('finance:add_monthly_limit')

        try:
            # Convert "YYYY-MM" to "YYYY-MM-01" (first day of the month)
            month_year = datetime.strptime(month_year + "-01", "%Y-%m-%d").date()
            monthly_limit = float(monthly_limit)

            if monthly_limit <= 0:
                messages.error(request, "Monthly limit must be greater than zero.")
                return redirect('finance:add_monthly_limit')

        except ValueError:
            messages.error(request, "Invalid input format.")
            return redirect('finance:add_monthly_limit')

        # Prevent duplicate entries for the same user & month
        if MonthlyLimit.objects.filter(user=request.user, month_year=month_year).exists():
            messages.error(request, "You have already set a limit for this month.")
            return redirect('finance:add_monthly_limit')

        MonthlyLimit.objects.create(user=request.user, month_year=month_year, monthly_limit=monthly_limit)
        messages.success(request, "Monthly limit added successfully!")
        return redirect('finance:monthly_limit_list')

    breadcrumbs = [
        {'name': 'Monthly Limits', 'url': reverse('finance:monthly_limit_list')},
        {'name': 'Add Monthly Limit', 'url': request.path}
    ]
    
    return render(request, 'finance/monthly_limit_form.html', {'title': 'Add Monthly Limit', 'breadcrumbs': breadcrumbs})



@login_required
def edit_monthly_limit(request, pk):
    """Handle editing an existing monthly limit."""
    limit = get_object_or_404(MonthlyLimit, pk=pk, user=request.user)

    if request.method == 'POST':
        month_year = request.POST.get('month_year')
        monthly_limit = request.POST.get('monthly_limit')

        if not month_year or not monthly_limit:
            messages.error(request, "All fields are required.")
            return redirect('finance:edit_monthly_limit', pk=pk)

        try:
            # Convert "YYYY-MM" to "YYYY-MM-01"
            month_year = datetime.strptime(month_year + "-01", "%Y-%m-%d").date()
            monthly_limit = float(monthly_limit)

            if monthly_limit <= 0:
                messages.error(request, "Monthly limit must be greater than zero.")
                return redirect('finance:edit_monthly_limit', pk=pk)

        except ValueError:
            messages.error(request, "Invalid input format.")
            return redirect('finance:edit_monthly_limit', pk=pk)

        limit.month_year = month_year
        limit.monthly_limit = monthly_limit
        limit.save()
        messages.success(request, "Monthly limit updated successfully!")
        return redirect('finance:monthly_limit_list')

    breadcrumbs = [
        {'name': 'Monthly Limits', 'url': reverse('finance:monthly_limit_list')},
        {'name': 'Edit Monthly Limit', 'url': request.path}
    ]
    
    return render(request, 'finance/monthly_limit_form.html', {'title': 'Edit Monthly Limit', 'limit': limit, 'breadcrumbs': breadcrumbs})


@login_required
def delete_monthly_limit(request, pk):
    """Delete a monthly limit."""
    limit = get_object_or_404(MonthlyLimit, pk=pk, user=request.user)
    limit.delete()
    messages.success(request, "Monthly limit deleted successfully!")
    return redirect('finance:monthly_limit_list')


# Expense Categories
@login_required
def add_category(request):
    if request.method == 'POST':
        name = request.POST.get('category_name', '').strip()

        if not name:
            messages.error(request, 'Category name is required.')
            return redirect('finance:add_category')

        if ExpenseCategory.objects.filter(category_name=name).exists():
            messages.error(request, 'Category already exists.')
        else:
            ExpenseCategory.objects.create(category_name=name)
            messages.success(request, 'Category added successfully.')

        return redirect('finance:category_list')

    breadcrumbs = [
        {'name': 'Categories', 'url': reverse('finance:category_list')},
        {'name': 'Add Category', 'url': request.path}
    ]
    
    return render(request, 'finance/add_category.html', {'breadcrumbs': breadcrumbs})

@login_required
def category_list(request):
    categories = ExpenseCategory.objects.all().order_by('category_name')
    
    breadcrumbs = [{'name': 'Categories', 'url': reverse('finance:category_list')}]
    
    return render(request, 'finance/category_list.html', {'categories': categories, 'breadcrumbs': breadcrumbs})


@login_required
def edit_category(request, pk):
    category = get_object_or_404(ExpenseCategory, pk=pk)

    if request.method == 'POST':
        name = request.POST.get('name').strip()

        if not name:
            messages.error(request, 'Category name is required.')
            return redirect('finance:edit_category', pk=pk)

        if not ExpenseCategory.objects.filter(category_name=name).exclude(pk=pk).exists():
            category.category_name = name
            category.save()
            messages.success(request, 'Category updated successfully.')
        else:
            messages.error(request, 'Category name already exists.')

        return redirect('finance:category_list')

    breadcrumbs = [
        {'name': 'Categories', 'url': reverse('finance:category_list')},
        {'name': 'Edit Category', 'url': request.path}
    ]
    
    return render(request, 'finance/edit_category.html', {'category': category, 'breadcrumbs': breadcrumbs})

@login_required
def delete_category(request, pk):
    category = get_object_or_404(ExpenseCategory, pk=pk)

    if request.method == "POST":
        category.delete()
        messages.success(request, "Category deleted successfully.")
        return redirect("finance:category_list")

    # Prevent GET requests from reaching this view
    messages.error(request, "Invalid request method.")
    return redirect("finance:category_list")

# Income Categories
@login_required
def add_income_category(request):
    if request.method == 'POST':
        name = request.POST.get('category_name', '').strip()

        if not name:
            messages.error(request, 'Category name is required.')
            return redirect('finance:add_income_category')

        if IncomeCategory.objects.filter(category_name=name).exists():
            messages.error(request, 'Category already exists.')
        else:
            IncomeCategory.objects.create(category_name=name)
            messages.success(request, 'Category added successfully.')

        return redirect('finance:income_category_list')

    breadcrumbs = [
        {'name': 'Categories', 'url': reverse('finance:income_category_list')},
        {'name': 'Add Category', 'url': request.path}
    ]
    
    return render(request, 'finance/add_income_category.html', {'breadcrumbs': breadcrumbs})

@login_required
def income_category_list(request):
    categories = IncomeCategory.objects.all().order_by('category_name')
    
    breadcrumbs = [{'name': 'Categories', 'url': reverse('finance:income_category_list')}]
    
    return render(request, 'finance/income_category_list.html', {'categories': categories, 'breadcrumbs': breadcrumbs})


@login_required
def edit_income_category(request, pk):
    category = get_object_or_404(IncomeCategory, pk=pk)

    if request.method == 'POST':
        name = request.POST.get('name').strip()

        if not name:
            messages.error(request, 'Category name is required.')
            return redirect('finance:edit_income_category', pk=pk)

        if not IncomeCategory.objects.filter(category_name=name).exclude(pk=pk).exists():
            category.category_name = name
            category.save()
            messages.success(request, 'Category updated successfully.')
        else:
            messages.error(request, 'Category name already exists.')

        return redirect('finance:income_category_list')

    breadcrumbs = [
        {'name': 'Categories', 'url': reverse('finance:income_category_list')},
        {'name': 'Edit Category', 'url': request.path}
    ]
    
    return render(request, 'finance/edit_income_category.html', {'category': category, 'breadcrumbs': breadcrumbs})

@login_required
def delete_income_category(request, pk):
    category = get_object_or_404(IncomeCategory, pk=pk)

    if request.method == "POST":
        category.delete()
        messages.success(request, "Category deleted successfully.")
        return redirect("finance:income_category_list")

    # Prevent GET requests from reaching this view
    messages.error(request, "Invalid request method.")
    return redirect("finance:income_category_list")