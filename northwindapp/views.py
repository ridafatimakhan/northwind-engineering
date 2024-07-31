import os
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
import mimetypes
from django.shortcuts import render, redirect
from django.templatetags.static import static
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import PasswordChangeForm, CustomUserCreationForm
from django.contrib import messages
from .models import CustomUser, Report
from .forms import ReportForm
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from django.contrib import messages
from django.urls import reverse
from django.contrib.auth.views import PasswordResetView
from django.core.mail import send_mail
from .forms import ContactForm
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from googletrans import Translator
import json
from .forms import NewsletterForm
from .models import NewsletterSignup 
from django.conf import settings
from django import forms
from django.core.mail import EmailMessage, get_connection
from django.template.loader import render_to_string
from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.contrib.auth import get_user_model
# Create your views here.

def index(request):
    background_image_url = static('northwindapp/assets/bg-img/landing.jpg')
    return render(request, 'northwindapp/index.html', {'background_image_url': background_image_url})

def privacy_policy(request):
    background_image_url = static('northwindapp/assets/bg-img/landing.jpg')
    return render(request, 'northwindapp/privacy-policy.html', {'background_image_url': background_image_url})

def aeroelastic_simulations(request):
    return render(request, 'northwindapp/aeroelastic-simulations.html')

def certification_support(request):
    return render(request, 'northwindapp/certification-support.html')

def control_system(request):
    return render(request, 'northwindapp/control-system.html')

def wind_turbine_design(request):
    return render(request, 'northwindapp/wind-turbine-design.html')

def design_loads(request):
    return render(request, 'northwindapp/design-loads.html')

def power_curve(request):
    return render(request, 'northwindapp/power-curve.html')

def upgrade_kit_design(request):
    return render(request, 'northwindapp/upgrade-kit-design.html')

def wind_tunnel_testing(request):
    return render(request, 'northwindapp/wind-tunnel-testing.html')

def flap_development(request):
    return render(request, 'northwindapp/flap-development.html')


def login_view(request):
    background_image_url = static('northwindapp/assets/bg-img/landing.jpg')  # Get the URL for the background image

    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            if user.is_staff:
                return redirect('admin-dashboard')
            else:
                return redirect('user-dashboard')
        else:
            messages.error(request, 'Invalid email or password')
    return render(request, 'northwindapp/login.html', {'background_image_url': background_image_url})



def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    # Retrieve all clients, admin dashboard logic.
    clients = CustomUser.objects.filter(user_type='client')
    
    context = {
        'clients': clients,
    }
    
    return render(request, 'northwindapp/admin-dashboard.html', context)

#clients detail view.
@login_required
@user_passes_test(lambda u: u.is_staff)
def client_detail_view(request, client_id):
    client = get_object_or_404(CustomUser, pk=client_id)
    reports = Report.objects.filter(client=client)
    
    if request.method == 'POST':
        report_form = ReportForm(request.POST, request.FILES)
        if report_form.is_valid():
            report = report_form.save(commit=False)
            report.client = client
            report.save()
            return redirect('client-detail', client_id=client_id)
    else:
        report_form = ReportForm()

    context = {
        'client': client,
        'reports': reports,
        'report_form': report_form,
    }
    return render(request, 'northwindapp/client-detail.html', context)
#edit report view
@login_required
@user_passes_test(lambda u: u.is_staff)
def edit_report_view(request, report_id):
    report = get_object_or_404(Report, pk=report_id)
    if request.method == 'POST':
        form = ReportForm(request.POST, request.FILES, instance=report)
        if form.is_valid():
            form.save()
            return redirect('client-detail', client_id=report.client.pk)
    else:
        form = ReportForm(instance=report)
    return render(request, 'northwindapp/edit-report.html', {'form': form, 'report': report})

#download report view
@login_required
def download_report_view(request, report_id):
    report = get_object_or_404(Report, pk=report_id)
    
    # Check if the user is either an admin or the owner of the report
    if request.user.is_staff or request.user == report.client:
        file_path = report.report_file.path
        if os.path.exists(file_path):
            with open(file_path, 'rb') as fh:
                mime_type, _ = mimetypes.guess_type(file_path)
                response = HttpResponse(fh.read(), content_type=mime_type)
                response['Content-Disposition'] = 'attachment; filename=' + os.path.basename(file_path)
                return response
        else:
            return HttpResponse("File not found", status=404)
    else:
        return HttpResponse("You do not have permission to download this file", status=403)

#delete view
@login_required
@user_passes_test(lambda u: u.is_staff)
def delete_report_view(request, report_id):
    report = get_object_or_404(Report, pk=report_id)
    client_id = report.client.pk
    if request.method == 'POST':
        report.delete()
        return redirect('client-detail', client_id=client_id)
    return render(request, 'northwindapp/delete-report.html', {'report': report})


@login_required
def user_dashboard(request):
    client = request.user  # Get the logged-in user (assuming it's CustomUser)
    reports = Report.objects.filter(client=client)
    
    context = {
        'client_name': client.full_name,
        'reports': reports,
    }
    
    return render(request, 'northwindapp/user-dashboard.html', context)


# Admin to add users
User = get_user_model()
@login_required
@user_passes_test(lambda u: u.is_staff)
def create_client_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            # Save the new user
            user = form.save()
            
            # Send email notification
            send_mail(
                'Welcome to Northwind Engineering!',
                f'Dear {user.full_name},\n\n'
                f'Thank you for registering with us. Your account has been created successfully.\n\n'
                f'Your credentials are as follows:\n'
                f'Email: {user.email}\n'
                f'Password: {form.cleaned_data.get("password1")}\n\n'
                f'Best regards,\nNorthwind Engineering OÜ',
                'ridafatima0302@gmail.com',  # Replace with your 'from' email
                [user.email],
                fail_silently=False,
            )

            messages.success(request, 'Client created successfully!')
            return redirect('admin-dashboard')
    else:
        form = CustomUserCreationForm()

    context = {
        'form': form,
    }
    
    return render(request, 'northwindapp/create-client.html', context)

# client password change
@login_required
def client_password_change(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important to keep the user logged in
            messages.success(request, 'Your password was successfully updated!')
            return redirect('client-detail', client_id=request.user.pk)
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'northwindapp/password-change.html', {'form': form})

def client_password_reset(request):
    # Create an instance of PasswordResetView
    password_reset_view = PasswordResetView.as_view(
        template_name='northwindapp/password-reset.html',  # Your template for password reset form
        email_template_name='northwindapp/password-reset-email.html',  # Your email template
        success_url=reverse_lazy('password_reset_done'),  # URL to redirect after successful password reset
        form_class=PasswordResetForm,  # Form class for the password reset form
    )
    
    # If the request is POST, it means the form is being submitted
    if request.method == 'POST':
        # Delegate the POST request to PasswordResetView
        return password_reset_view(request)
    else:
        # If it's a GET request, render the password reset form
        return password_reset_view(request)


#delete client view
login_required
@user_passes_test(lambda u: u.is_staff)
def delete_client_view(request, client_id):
    client = get_object_or_404(CustomUser, pk=client_id)
    client.delete()
    messages.success(request, 'Client deleted successfully.')
    return redirect('admin-dashboard')

def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            phone = form.cleaned_data['phone']
            message = form.cleaned_data['message']
            
            # Construct the email message
            subject = f"New Contact Form Submission from {name}"
            email_message = f"Name: {name}\nEmail: {email}\nPhone: {phone}\nMessage:\n{message}"
            
            # Send the email
            send_mail(subject, email_message, email, ['ridafatima0302@gmail.com'])
            
            return redirect('success')  # Redirect to a success page or render a success template
    else:
        form = ContactForm()
    
    return render(request, 'northwindapp/contact.html', {'form': form})

translator = Translator()

@csrf_exempt
def translate_text(request):
    if request.method == 'POST':
        data = json.loads(request.body.decode('utf-8'))
        text = data.get('text')
        dest_lang = data.get('dest_lang')

        if not text or not dest_lang:
            return JsonResponse({'error': 'Invalid input'}, status=400)

        try:
            translation = translator.translate(text, dest=dest_lang)
            return JsonResponse({'translated_text': translation.text})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request method'}, status=400)

class NewsletterForm(forms.ModelForm):
    class Meta:
        model = NewsletterSignup
        fields = ['name', 'email', 'company']

def newsletter_signup(request):
    if request.method == 'POST':
        form = NewsletterForm(request.POST)
        if form.is_valid():
            # Process form data and save to the database
            form.save()

            # Get form data
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            company = form.cleaned_data['company']

            # Prepare email content
            subject = 'New Newsletter Signup'
            message = f'New newsletter signup:\n\nName: {name}\nEmail: {email}\nCompany: {company}'
            from_email = settings.EMAIL_HOST_USER
            to_email = 'ridafatima0302@gmail.com'  # Change to the recipient's email

            try:
                # Send email
                send_mail(subject, message, from_email, [to_email])
                email_sent = True
            except Exception as e:
                email_sent = False
                error_message = str(e)

            # Return a JSON response for AJAX
            if email_sent:
                return JsonResponse({'status': 'success', 'message': 'Thank you for subscribing!'})
            else:
                return JsonResponse({'status': 'error', 'message': f'Error sending email: {error_message}'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Invalid form submission.'})

    # Handle non-POST requests or redirects
    return redirect('home')  # Redirect to a specific page or return an error page