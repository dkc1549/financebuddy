from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'status', 'read', 'created_at')
    list_filter = ('notification_type', 'status', 'read')
    search_fields = ('user__username', 'message')
