from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

class CustomAuthBackend(ModelBackend):
    def authenticate(self, request, email=None, password=None, **kwargs):
        print("CustomAuthBackend: Called authenticate method")  # Debug statement
        UserModel = get_user_model()
        try:
            user = UserModel.objects.get(email=email)
            if not user.is_active:
                print("CustomAuthBackend: User is inactive")  # Debug statement
                return None
            if user.check_password(password):
                print("CustomAuthBackend: Password is correct")  # Debug statement
                return user
        except UserModel.DoesNotExist:
            print("CustomAuthBackend: User does not exist")  # Debug statement
            return None

    def get_user(self, user_id):
        UserModel = get_user_model()
        try:
            return UserModel.objects.get(pk=user_id)
        except UserModel.DoesNotExist:
            return None
