# northwindapp/management/commands/create_staff_user.py

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

CustomUser = get_user_model()

class Command(BaseCommand):
    help = 'Creates a staff user'

    def handle(self, *args, **kwargs):
        email = 'admin@example.com'
        password = 'admin_password'

        # Check if the user already exists
        if CustomUser.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING(f'User with email {email} already exists. Skipping creation.'))
            return
        
        # Create the user
        user = CustomUser.objects.create_user(email=email, password=password)
        user.is_staff = True
        user.save()

        self.stdout.write(self.style.SUCCESS(f'Staff user {email} created successfully.'))
