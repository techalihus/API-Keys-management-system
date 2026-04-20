import secrets
from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import AbstractUser, Group, Permission

# =========================
# Custom User Model
# =========================

class User(AbstractUser):
    company_name = models.CharField(max_length=255, blank=True, null=True)
    is_blocked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    # Fix reverse accessor clash with default auth.User
    groups = models.ManyToManyField(
        Group,
        related_name='custom_user_set',  # changed from default 'user_set'
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups'
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name='custom_user_set_permissions',  # changed from default 'user_set'
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions'
    )

    def __str__(self):
        return self.username
    
# ========================
# API Key Model
# =========================

class APIKey(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="api_keys"
    )

    name = models.CharField(max_length=100)

    key = models.CharField(
        max_length=64,
        unique=True,
        db_index=True,
        editable=False
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    last_used = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):

        if not self.key:
            self.key = secrets.token_hex(32)

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.user}"



# =========================
# Rate Limit Policy
# =========================

class RateLimitPolicy(models.Model):

    api_key = models.ForeignKey(
        APIKey,
        on_delete=models.CASCADE,
        related_name="rate_limit"
    )

    requests_per_minute = models.IntegerField(default=60)

    requests_per_hour = models.IntegerField(default=1000)

    requests_per_day = models.IntegerField(default=10000)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"RateLimit - {self.api_key}"
    
# =========================
# API Usage Tracking
# =========================

class APIUsage(models.Model):

    api_key = models.ForeignKey(
        APIKey,
        on_delete=models.CASCADE,
        related_name="usage_logs"
    )

    endpoint = models.CharField(max_length=255)

    method = models.CharField(max_length=10)

    status_code = models.IntegerField()

    ip_address = models.GenericIPAddressField()

    timestamp = models.DateTimeField(auto_now_add=True)

    response_time = models.FloatField(
        help_text="Response time in milliseconds",
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.api_key.name} - {self.endpoint} - {self.status_code}"
        
    

# =========================
# Abuse Detection / Blocking
# =========================

class BlockedAPIKey(models.Model):

    api_key = models.OneToOneField(
        APIKey,
        on_delete=models.CASCADE
    )

    reason = models.TextField()

    blocked_at = models.DateTimeField(auto_now_add=True)

    is_temporary = models.BooleanField(default=True)

    def __str__(self):
        return f"Blocked {self.api_key}"