from django import forms 

class NotificationFilterForm(forms.Form):
    is_read = forms.ChoiceField(
        choices=[('', 'All'), ('1', 'Read'), ('0', 'Unread')],
        widget=forms.Select(attrs={'class': 'form-select'}),
        required=False,
    )