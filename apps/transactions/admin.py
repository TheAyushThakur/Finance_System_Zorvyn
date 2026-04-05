from django.contrib import admin
from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'transaction_type', 'amount', 'category', 'date', 'created_at')
    list_filter = ('transaction_type', 'date', 'category')
    search_fields = ('user__username', 'description', 'notes')
    date_hierarchy = 'date'       
    ordering = ('-date',)