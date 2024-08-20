import os
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, HttpResponseBadRequest
import mimetypes
from django.shortcuts import render, redirect
from django.templatetags.static import static
from django.contrib.auth import authenticate, logout
from django.contrib.auth import authenticate, login as auth_login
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
from django.contrib.auth import authenticate, login as auth_login
from django.template.loader import get_template
import xhtml2pdf.pisa as pisa
import io
from django.utils import timezone
from datetime import timedelta
import calendar
from django.core.mail import send_mail
from django.conf import settings
from django.templatetags.static import static  # Import the static function
from .models import UnsubscribeReason
from django.views.decorators.http import require_POST

# Create your views here.

def index(request):
    background_image_url = static('northwindapp/assets/bg-img/landing.jpg')
    return render(request, 'northwindapp/index.html', {'background_image_url': background_image_url})


def login_view(request):
    background_image_url = static('northwindapp/assets/bg-img/landing.jpg')

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, email=email, password=password)
        
        if user is not None:
            if user.is_active:
                auth_login(request, user)
                if user.is_staff:
                    return redirect('admin-dashboard')
                else:
                    return redirect('user-dashboard')
            else:
                messages.error(request, 'Your account has been deactivated.')
        else:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'northwindapp/login.html', {'background_image_url': background_image_url})

def logout_view(request):
    logout(request)
    return redirect('login')

#admin dashboard 
@login_required
@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    # Retrieve active and inactive clients
    active_clients = CustomUser.objects.filter(user_type='client', is_active=True, is_superuser=False)
    inactive_clients = CustomUser.objects.filter(user_type='client', is_active=False, is_superuser=False)
    
    context = {
        'active_clients': active_clients,
        'inactive_clients': inactive_clients,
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

#delete report view
@login_required
@user_passes_test(lambda u: u.is_staff)
def delete_report_view(request, report_id):
    report = get_object_or_404(Report, pk=report_id)
    client_id = report.client.pk
    if request.method == 'POST':
        report.delete()
        return redirect('client-detail', client_id=client_id)
    return render(request, 'northwindapp/delete-report.html', {'report': report})

#user-dashboard
@login_required
def user_dashboard(request):
    client = request.user  # Get the logged-in user (assuming it's CustomUser)
    if not client.is_active:
        messages.error(request, 'deactivated')
        return redirect('login')
    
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
                'Welcome to Northwind Engineering OÜ!',
                f'Dear {user.full_name},\n\n'
                f'Thank you for registering with us. Your account has been created successfully.\n\n'
                f'Your credentials are as follows:\n'
                f'Email: {user.email}\n'
                f'Password: {form.cleaned_data.get("password1")}\n\n'
                f'Best regards,\nNorthwind Engineering OÜ',
                'drew@northwindengineering.com',  # Replace with your 'from' email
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

#password reset, forgot password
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


#deactivate client view
login_required
@user_passes_test(lambda u: u.is_staff)
def deactivate_client_view(request, client_id):
    client = get_object_or_404(get_user_model(), pk=client_id)
    client.is_active = False  # Deactivate the client
    client.save()
    messages.success(request, 'Client deactivated successfully.')
    return redirect('admin-dashboard')

# Reactivate client view
@login_required
@user_passes_test(lambda u: u.is_staff)
def reactivate_client_view(request, client_id):
    client = get_object_or_404(get_user_model(), pk=client_id)
    client.is_active = True  # Reactivate the client
    client.save()
    messages.success(request, 'Client reactivated successfully.')
    return redirect('admin-dashboard')

# Delete client view
@login_required
@user_passes_test(lambda u: u.is_staff)
def delete_client_view(request, client_id):
    client = get_object_or_404(get_user_model(), pk=client_id)
    client.delete()  # Permanently delete the client from the database
    messages.success(request, 'Client deleted successfully.')
    return redirect('admin-dashboard')

#contact form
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
            send_mail(subject, email_message, email, ['drew@northwindengineering.com'])
            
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
            signup = form.save()

            name = signup.name
            email = signup.email

            subject = 'Welcome to Northwind Engineering'
            unsubscribe_url = request.build_absolute_uri(reverse('unsubscribe'))
            logo_url = request.build_absolute_uri(static('northwindapp/assets/logos/northwindEngineeringLogo.jpg'))  # Correctly build the logo URL
            message = f"""
                <html>
                <body>
                    <p>Dear {name},</p>
                    <p>Thank you for joining the Northwind Engineering newsletter! We are excited to have you on board.</p>
                    <p>If you ever wish to unsubscribe, please click the button below:</p>
                    <p><a href="{unsubscribe_url}" style="display:inline-block; padding:10px 20px; background-color:#f44336; color:#ffffff; text-decoration:none; border-radius:5px;">Unsubscribe</a></p>
                    <p>Best regards,<br>The Northwind Engineering OÜ</p>
                    <br>
                    <img src="{logo_url}" alt="Northwind Engineering Logo" style="width:200px; height:auto;">
                </body>
                </html>
            """

            from_email = settings.EMAIL_HOST_USER
            to_email = email

            try:
                send_mail(subject, "", from_email, [to_email], html_message=message)
                email_sent = True
            except Exception as e:
                email_sent = False
                error_message = str(e)

            if email_sent:
                return JsonResponse({'status': 'success', 'message': 'Thank you for subscribing!'})
            else:
                return JsonResponse({'status': 'error', 'message': f'Error sending email: {error_message}'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Invalid form submission.'})

    return redirect('home')

def latest_newsletter_signups(request):
    # Query to get the last 10 signups
    signups = NewsletterSignup.objects.all().order_by('-id')[:10]

    # Calculate statistics
    now = timezone.now()
    five_years_ago = now - timedelta(days=5*365)
    one_year_ago = now - timedelta(days=365)
    six_months_ago = now - timedelta(days=182)
    three_months_ago = now - timedelta(days=91)
    last_month_ago = now - timedelta(days=30)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)  # Start of today
    today_end = now.replace(hour=23, minute=59, second=59, microsecond=999999)  # End of today

    stats = {
        'five_years': NewsletterSignup.objects.filter(created_at__gte=five_years_ago).count(),
        'one_year': NewsletterSignup.objects.filter(created_at__gte=one_year_ago).count(),
        'six_months': NewsletterSignup.objects.filter(created_at__gte=six_months_ago).count(),
        'three_months': NewsletterSignup.objects.filter(created_at__gte=three_months_ago).count(),
        'last_month': NewsletterSignup.objects.filter(created_at__gte=last_month_ago).count(),
        'today': NewsletterSignup.objects.filter(created_at__range=(today_start, today_end)).count(),
    }

    return render(request, 'northwindapp/latest_signups.html', {'signups': signups, 'stats': stats})

def download_signups_pdf(request):
    signups = NewsletterSignup.objects.all().order_by('-id')
    template = get_template('northwindapp/signups_pdf.html')
    html = template.render({'signups': signups})

    # Create a PDF from the HTML
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="newsletter_signups.pdf"'
    
    # Convert HTML to PDF using xhtml2pdf
    pisa_status = pisa.CreatePDF(io.StringIO(html), dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response

def signup_stats(request):
    filter = request.GET.get('filter', 'current_month')
    now = timezone.now()

    if filter == '5_years':
        start_date = now - timedelta(days=5*365)
        labels = [str(year) for year in range(start_date.year, now.year + 1)]
        counts = [NewsletterSignup.objects.filter(created_at__year=year).count() for year in range(start_date.year, now.year + 1)]
    elif filter == '1_year':
        start_date = now - timedelta(days=365)
        labels = [calendar.month_name[month] for month in range(1, 13)]
        counts = [NewsletterSignup.objects.filter(created_at__month=month, created_at__year=now.year).count() for month in range(1, 13)]
    elif filter == 'six_months':
        start_date = now - timedelta(days=182)
        labels = [calendar.month_name[(now.month - i) % 12] for i in range(6)]
        counts = [NewsletterSignup.objects.filter(created_at__month=(now.month - i) % 12, created_at__year=now.year).count() for i in range(6)]
    elif filter == 'three_months':
        start_date = now - timedelta(days=91)
        labels = [calendar.month_name[(now.month - i) % 12] for i in range(3)]
        counts = [NewsletterSignup.objects.filter(created_at__month=(now.month - i) % 12, created_at__year=now.year).count() for i in range(3)]
    elif filter == 'last_month':
        start_date = now - timedelta(days=30)
        labels = [calendar.month_name[now.month - 1]]
        counts = [NewsletterSignup.objects.filter(created_at__month=now.month - 1, created_at__year=now.year).count()]
    elif filter == 'today':
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        labels = ['Today']
        counts = [NewsletterSignup.objects.filter(created_at__date=start_date.date()).count()]
    elif filter == 'current_month':
        start_date = now.replace(day=1)
        labels = [calendar.month_name[now.month]]
        counts = [NewsletterSignup.objects.filter(created_at__month=now.month, created_at__year=now.year).count()]
    else:
        start_date = now - timedelta(days=30)
        labels = ['Last 30 Days']
        counts = [NewsletterSignup.objects.filter(created_at__gte=start_date).count()]

    return JsonResponse({'labels': labels, 'counts': counts})

@require_POST
def unsubscribe(request):
    email = request.POST.get('email')
    reason = request.POST.get('reason', '')

    if not email:
        return HttpResponseBadRequest('Email is required.')

    try:
        # Remove the email from the NewsletterSignup model
        deleted_count, _ = NewsletterSignup.objects.filter(email=email).delete()

        if deleted_count == 0:
            return HttpResponseBadRequest('Email not found.')

        # Save the reason for unsubscribing
        UnsubscribeReason.objects.create(email=email, reason=reason)

        # Redirect to a success page or show a success message
        return redirect('unsubscribe_success')

    except Exception as e:
        return HttpResponseBadRequest(f'An error occurred: {str(e)}')

def unsubscribe_page(request):
    # Render the unsubscribe form page
    return render(request, 'northwindapp/unsubscribe.html')

def unsubscribe_success(request):
    return render(request, 'northwindapp/unsubscribe_success.html')



def generate_pdf(request):
    # Retrieve all unsubscribe reasons from the database
    unsubscribe_reasons = UnsubscribeReason.objects.all()
    
    # Render the HTML content using a template
    html_string = render_to_string('northwindapp/unsubscribe_reasons_pdf.html', {'unsubscribe_reasons': unsubscribe_reasons})
    
    # Create a response object to hold the PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="unsubscribe_reasons.pdf"'
    
    # Convert HTML to PDF
    pisa_status = pisa.CreatePDF(html_string, dest=response)
    
    # Check if the PDF was created successfully
    if pisa_status.err:
        return HttpResponse('We encountered an error while generating the PDF.')
    
    return response

def test_template(request):
    return render(request, 'northwindapp/test_template.html')