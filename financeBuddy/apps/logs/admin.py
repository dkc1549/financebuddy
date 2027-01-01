from django.contrib import admin

from .models import ActivityLog


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action_type', 'table_name', 'record_id', 'action_timestamp')
    list_filter = ('action_type', 'table_name')
    search_fields = ('user__username', 'description')
