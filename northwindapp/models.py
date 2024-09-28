# models.py

from django.contrib.auth.models import AbstractUser
from django.db import models
from .managers import CustomUserManager
from django.conf import settings
from django.utils import timezone


class CustomUser(AbstractUser):
    username = None
    full_name = models.CharField('full name', max_length=255, blank=True)
    email = models.EmailField('email address', unique=True)
    phone_number = models.CharField('phone number', max_length=15, blank=True)
    address = models.TextField('address', blank=True)

    USER_TYPE_CHOICES = (
        ('admin', 'Admin'),
        ('client', 'Client'),
    )
    user_type = models.CharField('user type', max_length=10, choices=USER_TYPE_CHOICES, default='client')

    USERNAME_FIELD = 'email'  # Use email as the unique identifier for authentication
    REQUIRED_FIELDS = []  # No additional fields required for creating a user

    objects = CustomUserManager()  # Set your CustomUserManager as the default manager

    def __str__(self):
        return self.email  # Customize the string representation to use email

    

  #reports model  
class Report(models.Model):
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    report_file = models.FileField(upload_to='reports/')
    description = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.client.full_name} - {self.description}"
    
class NewsletterSignup(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    company = models.CharField(max_length=100)
    created_at = models.DateTimeField(default=timezone.now, editable=False)
    
    
    def __str__(self):
        return f"{self.name} ({self.email})"

class UnsubscribeReason(models.Model):
    email = models.EmailField()
    reason = models.TextField(blank=True, null=True)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.email} - {self.date.strftime('%Y-%m-%d %H:%M:%S')}"    

#visit model

class VisitLog(models.Model):
    ip_address = models.GenericIPAddressField()
    path = models.CharField(max_length=255)
    user_agent = models.TextField()
    time = models.DateTimeField(auto_now_add=True)
    cookies = models.JSONField()

    def __str__(self):
        return f"{self.ip_address} visited {self.path} at {self.time}"    