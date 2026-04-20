# views.py
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import User, APIKey, RateLimitPolicy, APIUsage, BlockedAPIKey
from .serializers import (
    UserSerializer, APIKeySerializer, RateLimitPolicySerializer,
    APIUsageSerializer, BlockedAPIKeySerializer
)
from .permissions import IsAdmin, IsOwner, IsAdminOrOwner, ReadOnly


# =========================
# User ViewSet
# =========================
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action == 'create':
            # Anyone can sign up
            return [AllowAny()]
        # Only admin can list/update/delete users
        return [IsAdmin()]


# =========================
# API Key ViewSet
# =========================
class APIKeyViewSet(viewsets.ModelViewSet):
    queryset = APIKey.objects.all()

    serializer_class = APIKeySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        user = self.request.user

        if user.is_staff:
            return APIKey.objects.all()

        return APIKey.objects.filter(user=user)

    def perform_create(self, serializer):

        serializer.save(user=self.request.user)
        


# =========================
# Rate Limit Policy ViewSet
# =========================
class RateLimitPolicyViewSet(viewsets.ModelViewSet):
    queryset = RateLimitPolicy.objects.all()
    serializer_class = RateLimitPolicySerializer
    permission_classes = [IsAdmin]  # Only admins manage rate limits


# =========================
# API Usage ViewSet
# =========================
# class APIUsageViewSet(viewsets.ReadOnlyModelViewSet):
#     queryset = APIUsage.objects.all()
#     serializer_class = APIUsageSerializer

#     def get_permissions(self):
#         user = self.request.user
#         if user.is_staff:
#             return [IsAdmin()]
#         # Normal users can only see usage for their API keys
#         return [IsOwner()]

#     def get_queryset(self):
#         user = self.request.user
#         if user.is_staff:
#             return APIUsage.objects.all()
#         return APIUsage.objects.filter(api_key__user=user)

class APIUsageViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = APIUsage.objects.all()
    serializer_class = APIUsageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        user = self.request.user

        # Admin can see all logs
        if user.is_staff:
            return APIUsage.objects.all()

        # Normal user can only see their API key logs
        return APIUsage.objects.filter(api_key__user=user)
# =========================
# Blocked API Key ViewSet
# =========================
class BlockedAPIKeyViewSet(viewsets.ModelViewSet):
    queryset = BlockedAPIKey.objects.all()
    serializer_class = BlockedAPIKeySerializer
    permission_classes = [IsAdmin]  # Only admins can block/unblock API keys