from django.contrib import admin

from .models import Integration


@admin.register(Integration)
class IntegrationAdmin(admin.ModelAdmin):
    list_display = ('user', 'provider_name', 'connected_at')
    search_fields = ('user__username', 'provider_name')
