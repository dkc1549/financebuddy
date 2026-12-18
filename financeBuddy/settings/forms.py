from django import forms 
from .models import UserSetting

class UserSettingForm(forms.ModelForm):
    class Meta:
        model = UserSetting
        fields = ['currency', 'notification_frequency']
        widgets = {
            'currency': forms.Select(attrs={'class': 'form-select'}),
            'notification_frequency': forms.Select(attrs={'class': 'form-select'}),
        }