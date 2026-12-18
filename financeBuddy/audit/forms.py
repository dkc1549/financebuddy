from django import forms 

class AuditLogSearchForm(forms.Form):
    keyword = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search Audit Logs'}),
        required=False,
    )