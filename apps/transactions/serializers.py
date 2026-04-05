from datetime import date
from rest_framework import serializers
from .models import Transaction
from apps.categories.serializers import CategorySerializer


class TransactionSerializer(serializers.ModelSerializer):
    category_detail = CategorySerializer(source='category', read_only=True)

    class Meta:
        model = Transaction
        fields = (
            'id', 'amount', 'transaction_type', 'category',
            'category_detail', 'description', 'date',
            'notes', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class TransactionWriteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Transaction
        fields = (
            'amount', 'transaction_type', 'category', 'description', 'date', 'notes'
        )

    def validate_date(self, value):
        """
        Reject future dates — you can't record a transaction
        that hasn't happened yet.
        """
        if value > date.today():
            raise serializers.ValidationError(
                'Transaction date cannot be in the future.'
            )
        return value
    
    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError('Amount must be greater than zero.')
        return value

    def validate_category(self, value): 
        if value and value.user != self.context['request'].user:
            raise serializers.ValidationError('This category does not belong to you.')
        return value

    def validate(self, attrs):
        category = attrs.get('category')
        transaction_type = attrs.get('transaction_type')

        if category and transaction_type:
            if category.category_type != transaction_type:
                raise serializers.ValidationError({
                    'category': (
                        f'Category type ["{category.category_type}"] does not '
                        f'match transaction type ["{transaction_type}"].'
                    )
                })
        return attrs