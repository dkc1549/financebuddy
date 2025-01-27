from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from . models import Income, Expense, MonthlyLimit, ExpenseCategory

# Create your views here.

@login_required
def income_list(request):
    incomes = Income.objects.filter(user=request.user)
    return render(request, 'finance/income_list.html', {'incomes': incomes})

@login_required
def add_income(request):
    if request.method == 'POST':
        amount = request.POST['amount']
        source = request.POST['source']
        description = request.POST['description']
        Income.objects.create(user=request.user, amount=amount, source=source, description=description)
        return redirect('finance:income_list')

    return render(request, 'finance/add_income.html')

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
def expense_detail(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    return render(request, 'finance/expense_detail.html', {'expense': expense})

@login_required
def monthly_limit_list(request):
    limits = MonthlyLimit.objects.filter(user=request.user)
    return render(request, 'finance/monthly_limit_list.html', {'limits': limits})

@login_required
def category_list(request):
    categories = ExpenseCategory.objects.all()
    return render(request, 'finance/category_list.html', {'categories': categories})