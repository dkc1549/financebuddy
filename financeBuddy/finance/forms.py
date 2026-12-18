from django import forms
from .models import Income, Expense, MonthlyLimit

class IncomeForm(forms.ModelForm):
    class Meta:
        model = Income
        fields = ['amount', 'source', 'description']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Amount'}),
            'source': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Source'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Description', 'rows': 3}),
        }
        
class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['amount', 'category', 'description']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Amount'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Description', 'rows': 3}),
        }
        
class MonthlyLimitForm(forms.ModelForm):
    class Meta:
        model = MonthlyLimit
        fields = ['month', 'year', 'limit']
        widgets = {
            'month': forms.Select(attrs={'class': 'form-select'}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Year'}),
            'limit': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Monthly Limit'}),
        }