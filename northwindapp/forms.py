from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from .models import Report
from django.core.exceptions import ValidationError
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.contrib.auth.forms import PasswordChangeForm
from django.core.files.storage import default_storage



CustomUser = get_user_model()

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('email', 'full_name', 'phone_number', 'address', 'user_type')

    password1 = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter the password'}),
        help_text="Password must contain at least 8 characters, including a number and special character."
    )

    password2 = forms.CharField(
        label="Password confirmation",
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm the password'}),
        strip=False,
        help_text="Enter the same password as before, for verification."
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set placeholders for other fields if needed
        self.fields['email'].widget.attrs.update({'placeholder': 'Enter the email'})
        self.fields['full_name'].widget.attrs.update({'placeholder': 'Enter the full name'})
        self.fields['phone_number'].widget.attrs.update({'placeholder': 'Enter the phone number'})
        self.fields['address'].widget.attrs.update({'placeholder': 'Enter the address'})
        # Set an empty label for the ChoiceField to act as a placeholder
        self.fields['user_type'].empty_label = 'Select user type'

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError("This email address is already taken.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])  # Set the hashed password
        if commit:
            user.save()
        return user
    #reports form
class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['report_file', 'description']
        validators = {
            'report_file': [
                FileExtensionValidator(
                    allowed_extensions=['pdf', 'docx', 'xlsx', 'csv', 'pptx', 'zip', 'png', 'jpg']
                )
            ]
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['report_file'].required = False  # Allow updating without requiring a new file

    def clean_report_file(self):
        report_file = self.cleaned_data.get('report_file')
        if report_file:
            # Only check for existence if the file is not a new upload
            if hasattr(self.instance, 'report_file') and self.instance.report_file and report_file.name == self.instance.report_file.name:
                file_path = self.instance.report_file.name
                if not default_storage.exists(file_path):
                    raise ValidationError("The file no longer exists.")
            
            # Check for file size
            max_size = settings.FILE_UPLOAD_MAX_SIZE
            if report_file.size > max_size:
                raise ValidationError("File size exceeds the allowed limit.")

        return report_file

    def save(self, commit=True):
        instance = super().save(commit=False)

        # Check if the report file should be cleared
        if not self.cleaned_data.get('report_file'):
            if instance.report_file and not default_storage.exists(instance.report_file.name):
                instance.report_file = None

        if commit:
            instance.save()

        return instance

    
class PasswordChangeForm(PasswordChangeForm):
    def __init__(self, user, *args, **kwargs):
        super().__init__(user, *args, **kwargs)


#cotact form for the index.html page
class ContactForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    phone = forms.CharField(max_length=15)
    message = forms.CharField(widget=forms.Textarea)        


#form for newsletter
class NewsletterForm(forms.Form):
    name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)
    company = forms.CharField(max_length=100, required=True)   