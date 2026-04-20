# admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, APIKey, RateLimitPolicy, APIUsage, BlockedAPIKey


# =========================
# Custom User Admin
# =========================
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'company_name', 'is_staff', 'is_active', 'is_blocked', 'date_joined')
    list_filter = ('is_staff', 'is_active', 'is_blocked')
    search_fields = ('username', 'email', 'company_name')
    ordering = ('-date_joined',)
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Personal Info', {'fields': ('company_name',)}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'is_blocked', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'company_name', 'is_active', 'is_staff', 'is_superuser'),
        }),
    )


# =========================
# API Key Admin
# =========================
@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'key', 'is_active', 'created_at', 'last_used')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'key', 'user__username')
    readonly_fields = ('key', 'created_at', 'last_used')


# =========================
# Rate Limit Policy Admin
# =========================
@admin.register(RateLimitPolicy)
class RateLimitPolicyAdmin(admin.ModelAdmin):
    list_display = ('api_key', 'requests_per_minute', 'requests_per_hour', 'requests_per_day', 'created_at')
    search_fields = ('api_key__name', 'api_key__user__username')
    readonly_fields = ('created_at',)


# =========================
# API Usage Admin
# =========================
@admin.register(APIUsage)
class APIUsageAdmin(admin.ModelAdmin):
    list_display = ('api_key', 'endpoint', 'method', 'status_code', 'ip_address', 'response_time', 'timestamp')
    list_filter = ('method', 'status_code', 'timestamp')
    search_fields = ('api_key__name', 'endpoint', 'ip_address')
    readonly_fields = ('api_key', 'endpoint', 'method', 'status_code', 'ip_address', 'response_time', 'timestamp')


# =========================
# Blocked API Key Admin
# =========================
@admin.register(BlockedAPIKey)
class BlockedAPIKeyAdmin(admin.ModelAdmin):
    list_display = ('api_key', 'reason', 'blocked_at', 'is_temporary')
    list_filter = ('is_temporary', 'blocked_at')
    search_fields = ('api_key__name', 'reason', 'api_key__user__username')
    readonly_fields = ('blocked_at',)