from django.contrib import admin

from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'is_replied', 'created_at')
    list_filter = ('is_replied',)
    search_fields = ('name', 'email', 'message')
