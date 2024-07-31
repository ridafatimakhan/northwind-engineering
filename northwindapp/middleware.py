# northwindapp/middleware.py
import logging
from datetime import datetime
from django.utils.timezone import make_aware

# Configure logging
logger = logging.getLogger(__name__)

class LogUserMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Log the visit
        self.log_visit(request)
        
        return response

    def log_visit(self, request):
        user_ip = self.get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        path = request.get_full_path()
        timestamp = make_aware(datetime.now())
        
        # Collect cookies information
        cookies = request.COOKIES

        # Log the visit data including cookies
        logger.info(f"Visit logged - IP: {user_ip}, Path: {path}, User Agent: {user_agent}, Time: {timestamp}, Cookies: {cookies}")

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
