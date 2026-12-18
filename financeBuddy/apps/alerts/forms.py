from django import forms
from .models import Warning

class ResolveAlertForm(forms.Form):
    alert_id = forms.IntegerField(widget=forms.HiddenInput())