from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from . models import Income, Expense, MonthlyLimit, ExpenseCategory

# Create your views here.
# Incomes
@login_required
def income_list(request):
    incomes = Income.objects.filter(user=request.user)
    return render(request, 'finance/income_list.html', {'incomes': incomes})

@login_required
def add_income(request):
    if request.method == 'POST':
        source = request.POST.get('source').strip()
        amount = request.POST.get('amount')
        description = request.POST.get('description', '').strip()

        # Ensure required fields are provided
        if not source or not amount:
            return render(request, 'finance/add_income.html', {
                'error': 'Source and amount are required.',
            })

        # Create the income
        Income.objects.create(
            user=request.user,
            source=source,
            amount=amount,
            description=description
        )

        return redirect('finance:income_list')

    return render(request, 'finance/add_income.html')

@login_required
def edit_income(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)

    if request.method == 'POST':
        source = request.POST.get('source').strip()
        amount = request.POST.get('amount')
        description = request.POST.get('description', '').strip()

        # Ensure required fields are provided
        if not source or not amount:
            return render(request, 'finance/edit_income.html', {
                'income': income,
                'error': 'Source and amount are required.',
            })

        # Update the income
        income.source = source
        income.amount = amount
        income.description = description
        income.save()

        return redirect('finance:income_list')

    return render(request, 'finance/edit_income.html', {'income': income})

@login_required
def delete_income(request, pk):
    income = get_object_or_404(Income, pk=pk, user=request.user)
    if request.method == 'POST':
        income.delete()
        return redirect('finance:income_list')
    return render(request, 'finance/delete_income.html', {'income': income})



# Expenses
@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user)
    return render(request, 'finance/expense_list.html', {'expenses': expenses})

@login_required
def add_expense(request):
    categories = ExpenseCategory.objects.all()
    if request.method == 'POST':
        amount = request.POST['amount']
        category_name = request.POST['category'].strip()
        description = request.POST['description']

        # Check if the category exists, otherwise create it
        category, created = ExpenseCategory.objects.get_or_create(category_name=category_name)

        # Create the Expense object
        Expense.objects.create(
            user=request.user,
            amount=amount,
            category=category,
            description=description
        )

        return redirect('finance:expense_list')

    return render(request, 'finance/add_expense.html', {'categories': categories})

@login_required
def edit_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    categories = ExpenseCategory.objects.all()

    if request.method == 'POST':
        amount = request.POST.get('amount')
        category_name = request.POST.get('category').strip()
        description = request.POST.get('description')

        # Ensure required fields are provided
        if not amount or not category_name or not description:
            return render(request, 'finance/edit_expense.html', {
                'expense': expense,
                'categories': categories,
                'error': 'All fields are required.',
            })

        # Get or create the category
        category, _ = ExpenseCategory.objects.get_or_create(category_name=category_name)

        # Update the expense
        expense.amount = amount
        expense.category = category
        expense.description = description
        expense.save()

        return redirect('finance:expense_list')

    return render(request, 'finance/edit_expense.html', {'expense': expense, 'categories': categories})


@login_required
def expense_detail(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    return render(request, 'finance/expense_detail.html', {'expense': expense})

@login_required
def delete_expense(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == 'POST':
        expense.delete()
        return redirect('finance:expense_list')
    return render(request, 'finance/delete_expense.html', {'expense': expense})


# Monthly limits
@login_required
def monthly_limit_list(request):
    monthly_limits = MonthlyLimit.objects.filter(user=request.user).order_by('-year', '-month')
    return render(request, 'finance/monthly_limit_list.html', {'monthly_limits': monthly_limits})


@login_required
def add_monthly_limit(request):
    if request.method == 'POST':
        month = request.POST.get('month')
        year = request.POST.get('year')
        limit_amount = request.POST.get('limit_amount')

        # Create the MonthlyLimit
        MonthlyLimit.objects.create(
            user=request.user,
            month=month,
            year=year,
            limit_amount=limit_amount
        )

        return redirect('finance:monthly_limit_list')

    return render(request, 'finance/add_monthly_limit.html')

@login_required
def edit_monthly_limit(request, pk):
    monthly_limit = get_object_or_404(MonthlyLimit, pk=pk, user=request.user)

    if request.method == 'POST':
        monthly_limit.month = request.POST.get('month')
        monthly_limit.year = request.POST.get('year')
        monthly_limit.limit_amount = request.POST.get('limit_amount')
        monthly_limit.save()

        return redirect('finance:monthly_limit_list')

    return render(request, 'finance/edit_monthly_limit.html', {'monthly_limit': monthly_limit})

    
@login_required
def delete_monthly_limit(request, pk):
    monthly_limit = get_object_or_404(MonthlyLimit, pk=pk, user=request.user)
    if request.method == 'POST':
        monthly_limit.delete()
        return redirect('finance:monthly_limit_list')
    return render(request, 'finance/delete_monthly_limit.html', {'monthly_limit': monthly_limit})



# Category
@login_required
def add_category(request):
    if request.method == 'POST':
        name = request.POST.get('name').strip()
        description = request.POST.get('description', '').strip()

        # Ensure required fields are provided
        if not name:
            return render(request, 'finance/add_category.html', {
                'error': 'Category name is required.',
            })

        # Create the category
        # Ensure category doesn't already exist for the user
        if not ExpenseCategory.objects.filter(user=request.user, category_name=name).exists():
            ExpenseCategory.objects.create(user=request.user, category_name=name)
        return redirect('finance:category_list')

    return render(request, 'finance/add_category.html')

@login_required
def category_list(request):
    # categories = ExpenseCategory.objects.filter(user=request.user).order_by('category_name')
    categories = []
    return render(request, 'finance/category_list.html', {'categories': categories})


@login_required
def edit_category(request, pk):
    category = get_object_or_404(ExpenseCategory, pk=pk)

    if request.method == 'POST':
        name = request.POST.get('name').strip()
        description = request.POST.get('description', '').strip()

        # Ensure required fields are provided
        if not name:
            return render(request, 'finance/edit_category.html', {
                'category': category,
                'error': 'Category name is required.',
            })
            
        if not ExpenseCategory.objects.filter(user=request.user, category_name=name).exclude(pk=pk).exists():
            # Update the category
            category.category_name = name
            category.description = description
            category.save()

        return redirect('finance:category_list')

    return render(request, 'finance/edit_category.html', {'category': category})

@login_required
def delete_category(request, pk):
    category = get_object_or_404(ExpenseCategory, pk=pk, user=request.user)
    if request.method == 'POST':
        category.delete()
        return redirect('finance:category_list')
    return render(request, 'finance/delete_category.html', {'category': category})

