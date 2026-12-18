from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Message

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at', 'is_replied')
    search_fields = ('name', 'email')
    list_filter = ('is_replied', 'created_at')
    actions = ['mark_as_replied']

    def mark_as_replied(self, request, queryset):
        queryset.update(is_replied=True)
    mark_as_replied.short_description = "Mark selected messages as replied"