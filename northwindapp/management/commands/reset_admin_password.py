# northwindapp/management/commands/reset_admin_password.py

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

CustomUser = get_user_model()

class Command(BaseCommand):
    help = 'Reset password for the admin user'

    def handle(self, *args, **kwargs):
        email = 'admin@example.com'  # Replace with the admin user's email
        new_password = 'rida@ut.ee'  # Replace with your desired new password

        try:
            user = CustomUser.objects.get(email=email)
            user.set_password(new_password)
            user.save()
            self.stdout.write(self.style.SUCCESS(f'Password reset for {email} successfully. New password: {new_password}'))
        except CustomUser.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'User with email {email} does not exist.'))

