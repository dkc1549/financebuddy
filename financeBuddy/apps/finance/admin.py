from django.contrib import admin

from .models import Expense, ExpenseCategory, Income, IncomeCategory, MonthlyLimit


@admin.register(MonthlyLimit)
class MonthlyLimitAdmin(admin.ModelAdmin):
    list_display = ('user', 'month_year', 'monthly_limit')
    list_filter = ('month_year',)
    search_fields = ('user__username',)


@admin.register(IncomeCategory)
class IncomeCategoryAdmin(admin.ModelAdmin):
    list_display = ('category_name', 'created_at')
    search_fields = ('category_name',)


@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ('category_name', 'created_at')
    search_fields = ('category_name',)


@admin.register(Income)
class IncomeAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'category', 'date')
    list_filter = ('category', 'date')
    search_fields = ('user__username', 'description')


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'category', 'date', 'is_emergency')
    list_filter = ('category', 'is_emergency', 'date')
    search_fields = ('user__username', 'description')
