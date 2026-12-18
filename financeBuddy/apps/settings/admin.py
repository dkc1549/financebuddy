from django.contrib import admin

from .models import UserSetting


@admin.register(UserSetting)
class UserSettingAdmin(admin.ModelAdmin):
    list_display = ('user', 'currency', 'notification_frequency', 'created_at')
    filter_horizontal = ('default_categories',)
