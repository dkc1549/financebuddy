from django import forms 

class ReportGenerationForm(forms.Form):
    start_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        required=True,
    )
    end_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        required=True,
    )
    format = forms.ChoiceField(
        choices=[('pdf', 'PDF'), ('csv', 'CSV')],
        widget=forms.Select(attrs={'class': 'form-select'}),
    )