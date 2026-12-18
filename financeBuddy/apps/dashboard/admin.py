from django.contrib import admin

from .models import ExpenseAnalysis


@admin.register(ExpenseAnalysis)
class ExpenseAnalysisAdmin(admin.ModelAdmin):
    list_display = ('user', 'month_year', 'category', 'total_spent', 'avg_daily_spent')
    list_filter = ('month_year', 'category')
    search_fields = ('user__username',)
