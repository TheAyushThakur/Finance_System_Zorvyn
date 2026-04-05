from django.db import models
from apps.users.models import User
from apps.categories.models import Category

class Transaction(models.Model):
    
    """Model representing a financial transaction."""

    class transactionType(models.TextChoices):
        INCOME = 'income', 'INCOME'
        EXPENSE = 'expense', 'EXPENSE'

    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    category = models.ForeignKey(
            Category, 
            on_delete=models.SET_NULL, 
            null=True, 
            blank=True,
            related_name='transactions'
            )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_type = models.CharField(max_length=10, choices=transactionType.choices)
    description = models.TextField(blank=True, default='')
    date = models.DateField()
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = [ '-date', '-created_at']

    def __str__(self):
        return f"{self.transaction_type} | {self.amount} | {self.date}"
    


