from rest_framework.routers import DefaultRouter     
from .views import (
    UserViewSet, APIKeyViewSet, RateLimitPolicyViewSet,
    APIUsageViewSet, BlockedAPIKeyViewSet
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from django.urls import path, include

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'api-keys', APIKeyViewSet)
router.register(r'rate-limits', RateLimitPolicyViewSet)
router.register(r'api-usage', APIUsageViewSet)
router.register(r'blocked-keys', BlockedAPIKeyViewSet)

urlpatterns = router.urls

urlpatterns += [
    
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]