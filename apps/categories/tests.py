from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from apps.users.models import User
from .models import Category


class CategoryTests(TestCase):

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
            user=self.user,
            name='Salary',
            category_type='income'
        )

    def test_create_category(self):
        response = self.client.post('/api/categories/', {
            'name': 'Food',
            'category_type': 'expense',
            'description': 'Grocery and dining'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], 'Food')

    def test_list_only_own_categories(self):
        """
        User should only see their own categories,
        not categories belonging to other users.
        """
        Category.objects.create(
            user=self.other_user,
            name='Other Salary',
            category_type='income'
        )
        response = self.client.get('/api/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Extract names from paginated response
        names = [c['name'] for c in response.data['results']]
        self.assertIn('Salary', names)
        self.assertNotIn('Other Salary', names)

    def test_duplicate_category_name_rejected(self):
        """Same user cannot have two categories with the same name."""
        response = self.client.post('/api/categories/', {
            'name': 'Salary',    # already exists in setup
            'category_type': 'income'
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_transaction_count_is_zero_on_create(self):
        response = self.client.get(f'/api/categories/{self.category.pk}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['transaction_count'], 0)

    def test_delete_category(self):
        response = self.client.delete(f'/api/categories/{self.category.pk}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_cannot_access_other_users_category(self):
        other_cat = Category.objects.create(
            user=self.other_user,
            name='Other Food',
            category_type='expense'
        )
        response = self.client.get(f'/api/categories/{other_cat.pk}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)