from django import forms
from .models import ActivityLog

class LogSearchForm(forms.Form):
    keyword = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search Logs'}),
        required=False,
    )