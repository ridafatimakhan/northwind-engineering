from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist

CustomUser = get_user_model()

class Command(BaseCommand):
    help = 'Creates or updates a staff user'

    def add_arguments(self, parser):
        parser.add_argument('--email', type=str, required=True, help='Email address for the user')
        parser.add_argument('--password', type=str, required=True, help='Password for the user')
        parser.add_argument('--superuser', action='store_true', help='Create a superuser')
        parser.add_argument('--reset-password', action='store_true', help='Reset the password for an existing user')

    def handle(self, *args, **options):
        email = options['email']
        password = options['password']
        is_superuser = options['superuser']
        reset_password = options['reset_password']

        if reset_password:
            try:
                user = CustomUser.objects.get(email=email)
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(f'Password for user {email} has been reset successfully.'))
            except ObjectDoesNotExist:
                self.stdout.write(self.style.ERROR(f'No user found with email {email}.'))
            return

        # Create or update user
        if CustomUser.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING(f'User with email {email} already exists. Updating user.'))
            user = CustomUser.objects.get(email=email)
            user.set_password(password)
            user.is_staff = True
            if is_superuser:
                user.is_superuser = True
            user.save()
            self.stdout.write(self.style.SUCCESS(f'User {email} updated successfully.'))
        else:
            user = CustomUser.objects.create_user(email=email, password=password)
            user.is_staff = True
            if is_superuser:
                user.is_superuser = True
            user.save()
            self.stdout.write(self.style.SUCCESS(f'Staff user {email} created successfully.'))
