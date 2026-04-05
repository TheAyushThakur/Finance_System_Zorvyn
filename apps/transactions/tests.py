from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from apps.users.models import User
from apps.categories.models import Category
from .models import Transaction
from datetime import date, timedelta


class TransactionTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser', email='test@example.com',
            password='TestPass123!', role='viewer'
        )
        self.other_user = User.objects.create_user(
            username='otheruser', email='other@example.com',
            password='OtherPass123!', role='viewer'
        )
        self.client.force_authenticate(user=self.user)

        self.category = Category.objects.create(
            user=self.user, name='Salary', category_type='income'
        )
        self.transaction = Transaction.objects.create(
            user=self.user,
            category=self.category,
            amount='5000.00',
            transaction_type='income',
            date=date.today(),
            description='Test transaction'
        )

    def test_create_transaction(self):
        response = self.client.post('/api/transactions/', {
            'amount': '1000.00',
            'transaction_type': 'income',
            'category': self.category.pk,
            'date': str(date.today()),
            'description': 'Bonus'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['amount'], '1000.00')

    def test_negative_amount_rejected(self):
        response = self.client.post('/api/transactions/', {
            'amount': '-500.00',
            'transaction_type': 'expense',
            'date': str(date.today()),
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_zero_amount_rejected(self):
        response = self.client.post('/api/transactions/', {
            'amount': '0.00',
            'transaction_type': 'expense',
            'date': str(date.today()),
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_future_date_rejected(self):
        future_date = date.today() + timedelta(days=5)
        response = self.client.post('/api/transactions/', {
            'amount': '500.00',
            'transaction_type': 'income',
            'date': str(future_date),
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_category_type_mismatch_rejected(self):
        """Income transaction cannot use an expense category."""
        expense_cat = Category.objects.create(
            user=self.user, name='Food', category_type='expense'
        )
        response = self.client.post('/api/transactions/', {
            'amount': '500.00',
            'transaction_type': 'income',   # mismatch
            'category': expense_cat.pk,
            'date': str(date.today()),
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filter_by_transaction_type(self):
        response = self.client.get('/api/transactions/?transaction_type=income')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for t in response.data['results']:
            self.assertEqual(t['transaction_type'], 'income')

    def test_cannot_access_other_users_transaction(self):
        other_cat = Category.objects.create(
            user=self.other_user, name='Other', category_type='income'
        )
        other_transaction = Transaction.objects.create(
            user=self.other_user,
            category=other_cat,
            amount='3000.00',
            transaction_type='income',
            date=date.today()
        )
        response = self.client.get(f'/api/transactions/{other_transaction.pk}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_admin_can_see_all_transactions(self):
        admin = User.objects.create_user(
            username='admin', email='admin@example.com',
            password='AdminPass123!', role='admin'
        )
        self.client.force_authenticate(user=admin)
        response = self.client.get('/api/transactions/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Admin should see the transaction created in setUp
        ids = [t['id'] for t in response.data['results']]
        self.assertIn(self.transaction.pk, ids)