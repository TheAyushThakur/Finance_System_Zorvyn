from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from apps.users.models import User
from apps.categories.models import Category
from apps.transactions.models import Transaction
from datetime import date


class AnalyticsTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='analyst', email='analyst@example.com',
            password='AnalystPass123!', role='analyst'
        )
        self.viewer = User.objects.create_user(
            username='viewer', email='viewer@example.com',
            password='ViewerPass123!', role='viewer'
        )
        self.client.force_authenticate(user=self.user)

        income_cat = Category.objects.create(
            user=self.user, name='Salary', category_type='income'
        )
        expense_cat = Category.objects.create(
            user=self.user, name='Food', category_type='expense'
        )

        Transaction.objects.create(
            user=self.user, category=income_cat,
            amount='5000.00', transaction_type='income',
            date=date(2024, 6, 1)
        )
        Transaction.objects.create(
            user=self.user, category=expense_cat,
            amount='1500.00', transaction_type='expense',
            date=date(2024, 6, 15)
        )
        Transaction.objects.create(
            user=self.user, category=income_cat,
            amount='5000.00', transaction_type='income',
            date=date(2024, 7, 1)
        )

    def test_summary_returns_correct_totals(self):
        response = self.client.get('/api/analytics/summary/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data['data']
        self.assertEqual(float(data['total_income']), 10000.00)
        self.assertEqual(float(data['total_expenses']), 1500.00)
        self.assertEqual(float(data['net_balance']), 8500.00)
        self.assertEqual(data['transaction_count'], 3)

    def test_summary_empty_state(self):
        """A user with no transactions should get zeros not errors."""
        empty_user = User.objects.create_user(
            username='empty', email='empty@example.com',
            password='EmptyPass123!', role='viewer'
        )
        self.client.force_authenticate(user=empty_user)
        response = self.client.get('/api/analytics/summary/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data['data']
        self.assertEqual(float(data['total_income']), 0)
        self.assertEqual(float(data['total_expenses']), 0)
        self.assertEqual(float(data['net_balance']), 0)

    def test_category_breakdown_analyst_access(self):
        response = self.client.get('/api/analytics/by-category/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_category_breakdown_viewer_blocked(self):
        self.client.force_authenticate(user=self.viewer)
        response = self.client.get('/api/analytics/by-category/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_monthly_breakdown_groups_correctly(self):
        response = self.client.get('/api/analytics/monthly/?year=2024')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        months = response.data['data']['months']
        # We created transactions in June and July
        month_keys = [m['month'] for m in months]
        self.assertIn('2024-06', month_keys)
        self.assertIn('2024-07', month_keys)

    def test_recent_activity_returns_transactions(self):
        response = self.client.get('/api/analytics/recent/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data']['count'], 3)

    def test_recent_activity_limit(self):
        response = self.client.get('/api/analytics/recent/?limit=2')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['data']['transactions']), 2)