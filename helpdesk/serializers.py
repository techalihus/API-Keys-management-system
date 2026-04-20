from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import User, APIKey, RateLimitPolicy, APIUsage, BlockedAPIKey


# =========================
# User Serializer
# =========================


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=False,
        min_length=8,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'password',
            'company_name', 'is_active', 'is_blocked', 'date_joined'
        ]
        read_only_fields = ['date_joined', 'is_active']

    def create(self, validated_data):
        """
        Override create to hash password
        """
        password = validated_data.pop('password', None)
        if password:
            validated_data['password'] = make_password(password)
        user = super().create(validated_data)
        return user

    def update(self, instance, validated_data):
        """
        Override update to hash password if provided
        """
        password = validated_data.pop('password', None)
        if password:
            instance.password = make_password(password)

        # Update other fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance

    def validate_email(self, value):
        """
        Ensure email is unique
        """
        user = self.instance
        if User.objects.exclude(pk=getattr(user, 'pk', None)).filter(email=value).exists():
            raise serializers.ValidationError("This email is already in use.")
        return value
# =========================
# API Key Serializer
# =========================
class APIKeySerializer(serializers.ModelSerializer):

    class Meta:
        model = APIKey
        fields = [
            'id',
            'name',
            'key',
            'is_active',
            'created_at',
            'last_used'
        ]

        read_only_fields = [
            'key',
            'created_at',
            'last_used'
        ]

    def validate_name(self, value):
        user = self.context['request'].user

        if APIKey.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError(
                "You already have an API key with this name."
            )

        return value

# =========================
# Rate Limit Policy Serializer
# =========================
class RateLimitPolicySerializer(serializers.ModelSerializer):

    api_key = APIKeySerializer(read_only=True)

    api_key_id = serializers.PrimaryKeyRelatedField(
        queryset=APIKey.objects.all(),
        source="api_key",
        write_only=True
    )

    class Meta:
        model = RateLimitPolicy
        fields = [
            "id",
            "api_key",
            "api_key_id",
            "requests_per_minute",
            "requests_per_hour",
            "requests_per_day",
            "created_at"
        ]

        read_only_fields = ["created_at"]


# =========================
# API Usage Serializer
# =========================
class APIUsageSerializer(serializers.ModelSerializer):
    api_key = APIKeySerializer(read_only=True)

    class Meta:
        model = APIUsage
        fields = [
            'id', 'api_key', 'endpoint', 'method', 
            'status_code', 'ip_address', 'timestamp', 'response_time'
        ]
        read_only_fields = ['id', 'timestamp', 'response_time']


# =========================
# Blocked API Key Serializer
# =========================
class BlockedAPIKeySerializer(serializers.ModelSerializer):
    api_key = APIKeySerializer(read_only=True)

    class Meta:
        model = BlockedAPIKey
        fields = ['id', 'api_key', 'reason', 'blocked_at', 'is_temporary']
        read_only_fields = ['blocked_at']

    def validate_api_key(self, value):
        if BlockedAPIKey.objects.filter(api_key=value).exists():
            raise serializers.ValidationError("This API key is already blocked.")
        return value


    