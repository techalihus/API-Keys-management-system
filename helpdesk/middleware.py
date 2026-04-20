# middleware.py
import time
from django.utils.deprecation import MiddlewareMixin
from django.utils.timezone import now
from rest_framework.response import Response
from .models import APIKey, APIUsage

class APIUsageLoggingMiddleware(MiddlewareMixin):

    EXCLUDED_PATHS = [
        "/api/helpdesk/api-usage/",
        "/admin/",
    ]

    def process_request(self, request):
        request.start_time = time.time()

    def process_response(self, request, response):

        # ❌ Skip logging for usage endpoint
        if request.path in self.EXCLUDED_PATHS:
            return response

        auth_header = request.headers.get('Authorization', '')
        api_key_value = None

        if auth_header.startswith('Bearer '):
            api_key_value = auth_header.split(' ')[1]

        if not api_key_value:
            return response

        try:
            api_key = APIKey.objects.get(key=api_key_value, is_active=True)

            duration = (time.time() - getattr(request, 'start_time', time.time())) * 1000

            APIUsage.objects.create(
                api_key=api_key,
                endpoint=request.path,
                method=request.method,
                status_code=response.status_code,
                ip_address=self.get_client_ip(request),
                response_time=duration
            )

            api_key.last_used = now()
            api_key.save(update_fields=['last_used'])

        except APIKey.DoesNotExist:
            pass

        return response