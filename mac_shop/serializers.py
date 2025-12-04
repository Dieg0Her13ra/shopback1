from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model - returns basic user information.
    """
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name',
                  'date_joined', 'last_login', 'is_active']
        read_only_fields = ['id', 'date_joined', 'last_login', 'is_active']


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom JWT serializer that accepts email or username for authentication.
    The 'email_or_username' field can accept either username or email.
    """
    email_or_username = serializers.CharField(write_only=True)
    password = serializers.CharField(
        write_only=True, style={'input_type': 'password'})

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove the default username field
        if 'username' in self.fields:
            del self.fields['username']

    def validate(self, attrs):
        # Get the email_or_username and map it to username
        email_or_username = attrs.get('email_or_username')
        password = attrs.get('password')

        # Create a new attrs dict with 'username' key for parent validation
        credentials = {
            'username': email_or_username,
            'password': password
        }

        # Call parent validate with the transformed attributes
        return super().validate(credentials)
