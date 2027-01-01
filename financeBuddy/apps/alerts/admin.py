from django.contrib import admin

from .models import Warning


@admin.register(Warning)
class WarningAdmin(admin.ModelAdmin):
    list_display = ('user', 'status', 'week_start', 'read', 'created_at')
    list_filter = ('status', 'read')
    search_fields = ('user__username', 'message')
