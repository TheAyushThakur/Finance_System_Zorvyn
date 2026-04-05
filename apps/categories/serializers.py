from rest_framework import serializers
from .models import Category

class CategorySerializer(serializers.ModelSerializer):
    """ full serializer for reading category data"""
    transaction_count = serializers.SerializerMethodField()
    class Meta:
        model = Category
        fields = (
            'id', 'user', 'name', 'category_type', 'description', 'transaction_count', 'created_at'
        )
        read_only_fields = ('id', 'created_at')


    def get_transaction_count(self, obj):
            return obj.transactions.count()
        

class CategoryWriteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = ( 'name', 'category_type', 'description')
    
    def validate_name(self, value):
        """ checks that user already doesnt have category with this name """

        user = self.context['request'].user
        qs = Category.objects.filter(user=user, name__iexact=value)

        if self.instance:
            qs = qs.exclude(pk = self.instance.pk)

        if qs.exists():
            raise serializers.ValidationError(f'You already have a category namded {value}.')
        
        return value
        