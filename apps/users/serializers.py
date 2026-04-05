from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    
    password = serializers.CharField(
        write_only=True,      
        required=True,
        validators=[validate_password],
    )
    password2 = serializers.CharField(
        write_only=True,
        required=True,
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password2', 'role')
        extra_kwargs = {
            'email': {'required': True},
        }

    def validate_email(self, value):
        
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                'A user with this email already exists.'
            )
        return value.lower()
    
    def validate(self, attrs):
        """
        Object-level validation: runs after individual field validation.
        This is where we compare two fields against each other.
        """
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError(
                {'password': 'Passwords do not match.'}
            )
        return attrs

    def create(self, validated_data):
        """
        I am using create_user() instead of create() because
        create_user() hashes the password. Plain create() would
        store it as plain text which be insecure and unacceptable.
        """
        validated_data.pop('password2')  
        user = User.objects.create_user(**validated_data)
        return user

class LoginSerializer(serializers.Serializer):
    """
    Used only for request validation and Swagger documentation.
    Not a ModelSerializer because Login doesn't map to a model.
    """
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)

class UserSerializer(serializers.ModelSerializer):
   
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'date_joined')
        read_only_fields = fields


class UserUpdateSerializer(serializers.ModelSerializer):
  
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')

class RoleUpdateSerializer(serializers.Serializer):
    role = serializers.ChoiceField(
        choices=['viewer', 'analyst', 'admin'],
        help_text='Role to assign to the user.'
    )