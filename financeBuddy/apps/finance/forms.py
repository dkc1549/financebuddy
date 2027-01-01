from django import forms

from .models import Expense, Income, MonthlyLimit


class IncomeForm(forms.ModelForm):
    class Meta:
        model = Income
        fields = ['amount', 'category', 'description']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Amount', 'min': '0.01', 'step': '0.01'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Description', 'rows': 3}),
        }


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['amount', 'category', 'description', 'is_emergency']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Amount', 'min': '0.01', 'step': '0.01'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Description', 'rows': 3}),
            'is_emergency': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class MonthlyLimitForm(forms.ModelForm):
    class Meta:
        model = MonthlyLimit
        fields = ['month_year', 'monthly_limit']
        widgets = {
            'month_year': forms.DateInput(attrs={'class': 'form-control', 'type': 'month'}),
            'monthly_limit': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Monthly Limit', 'min': '0.01', 'step': '0.01'}),
        }
