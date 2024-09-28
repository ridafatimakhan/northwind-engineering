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
from django.http import HttpResponse, Http404
from django.utils import timezone
from datetime import timedelta
import calendar
from django.core.mail import send_mail
from django.conf import settings
from django.templatetags.static import static  # Import the static function
from .models import UnsubscribeReason
from django.views.decorators.http import require_POST
from urllib.parse import quote
import requests
from django.conf import settings
from .models import VisitLog


#home view
def index(request):
    background_image_url = static('northwindapp/assets/bg-img/landing_reduced.jpg')
    return render(request, 'northwindapp/index.html', {'background_image_url': background_image_url})


def login_view(request):
    background_image_url = static('northwindapp/assets/bg-img/landing_reduced.jpg')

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
    
    context = {
        'form': form,
        'report': report,
    }
    return render(request, 'northwindapp/edit-report.html', context)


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

@login_required
def user_report_download(request, report_id):
    try:
        # Retrieve the report that matches the report_id and belongs to the logged-in user
        report = Report.objects.get(id=report_id, client=request.user)
        file_path = os.path.join(settings.MEDIA_ROOT, report.report_file.name)
        
        # Check if the file exists on the server
        if os.path.exists(file_path):
            # Open the file and prepare it for download
            with open(file_path, 'rb') as file:
                response = HttpResponse(file.read(), content_type='application/pdf')
                response['Content-Disposition'] = f'attachment; filename={os.path.basename(file_path)}'
                return response
        else:
            raise Http404("File does not exist")
    except Report.DoesNotExist:
        raise Http404("You do not have permission to access this file")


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
             # Prepare the from email with the name and settings email
            from_email = f'Northwind Engineering OÜ <{settings.EMAIL_HOST_USER}>'

            # Send email notification
            send_mail(
                'Welcome to Northwind Engineering OÜ!',
                f'Dear {user.full_name},\n\n'
                f'Your account at www.northwindengineering.com has been created. To access your account, visit our website and click ‘Login’ on the top right corner of the page. All project reports and other deliverables will be located here.\n\n'
                f'Your credentials are as follows:\n'
                f'Email: {user.email}\n'
                f'Password: {form.cleaned_data.get("password1")}\n\n'
                f'Best regards,\nNorthwind Engineering OÜ',
                from_email, 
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
        
            # Send email notification
            send_mail(
                subject='Your Password Has Been Changed',
                message='Dear {},\n\nThis is a confirmation that your password was successfully changed. If you did not make this change, please contact our support team immediately.\n\nBest regards,\nNorthwind Engineering OÜ'.format(user.full_name),
                from_email='Northwind Engineering OÜ <drew@northwindengineering.com>',
                recipient_list=[user.email],
                fail_silently=False,
            )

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






def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        recaptcha_response = request.POST.get('g-recaptcha-response')

        # Verify reCAPTCHA
        verify_url = 'https://www.google.com/recaptcha/api/siteverify'
        data = {
            'secret': settings.RECAPTCHA_PRIVATE_KEY,  # Your private key
            'response': recaptcha_response
        }
        response = requests.post(verify_url, data=data)
        result = response.json()

        # Check if reCAPTCHA was successful and evaluate score
        if result.get('success') and result.get('score', 0) >= 0.5:  # Example threshold for v3
            if form.is_valid():
                name = form.cleaned_data['name']
                email = form.cleaned_data['email']
                phone = form.cleaned_data['phone']
                message = form.cleaned_data['message']

                # Construct the email message
                subject = f"New Contact Form Submission from {name}"
                email_message = f"Name: {name}\nEmail: {email}\nPhone: {phone}\nMessage:\n{message}"

                # Use the authenticated email as the sender
                from_email = f'Northwind Engineering <{settings.EMAIL_HOST_USER}>'

                # Send the email to the contact person
                send_mail(subject, email_message, from_email, ['ridafatima0302@gmail.com'])

                return redirect('success')  # Redirect to a success page or render a success template
            else:
                form.add_error(None, 'Form is invalid. Please check the fields and try again.')
        else:
            # Handle reCAPTCHA failure based on score
            if result.get('score', 0) < 0.5:
                form.add_error(None, 'Suspicious activity detected. Please try again.')
            else:
                form.add_error(None, 'Invalid reCAPTCHA. Please try again.')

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

            # URL-encode the email address
            encoded_email = quote(email)
            unsubscribe_url = request.build_absolute_uri(reverse('unsubscribe_page')) + f"?email={encoded_email}"

            subject = 'Northwind Engineering Newsletter'
            message = f"""
                <html>
                <body>
                    <p>Dear {name},</p>
                    <p>Thank you for joining the Northwind Engineering newsletter! You will hear from us every few months about interesting developments, tips and tricks about wind turbine design and modeling, industry news, and our exciting projects.</p>
                    <p>If you ever wish to unsubscribe, please click the button below:</p>
                    <p><a href="{unsubscribe_url}" style="display:inline-block; padding:10px 20px; background-color:#f44336; color:#ffffff; text-decoration:none; border-radius:5px;">Unsubscribe</a></p>
                    <p>Best regards,<br>Northwind Engineering OÜ</p>
                </body>
                </html>
            """

            from_email = f'Northwind Engineering <{settings.EMAIL_HOST_USER}>'
            to_email = email

            try:
                send_mail(subject, "", from_email, [to_email], html_message=message)
                return JsonResponse({'status': 'success', 'message': 'Thank you for subscribing!'})
            except Exception as e:
                return JsonResponse({'status': 'error', 'message': f'Error sending email: {str(e)}'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Invalid form submission.'})

    return redirect('home')

def add_newsletter_signup(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        company = request.POST.get('company')
        
        if name and email and company:
            NewsletterSignup.objects.create(name=name, email=email, company=company)
            messages.success(request, 'New signup added!')
        else:
            messages.error(request, 'Please fill out all fields.')
    
    return redirect('latest-newsletter-signups')

@require_POST
def delete_newsletter_signup(request):
    signup_id = request.POST.get('signup_id')
    if signup_id:
        count, _ = NewsletterSignup.objects.filter(id=signup_id).delete()
        if count:
            messages.success(request, 'Signup deleted successfully.')
        else:
            messages.error(request, 'Signup not found.')
    else:
        messages.error(request, 'No signup ID provided.')
    return redirect('latest-newsletter-signups')

def delete_unsubscribe_reason(request, id):
    reason = get_object_or_404(UnsubscribeReason, id=id)
    
    if request.method == 'POST':
        reason.delete()
        messages.success(request, 'Unsubscribe reason deleted successfully.')
    else:
        messages.error(request, 'Failed to delete unsubscribe reason.')
    
    return redirect('latest-newsletter-signups')

def latest_newsletter_signups(request):
    # Query to get the last 10 signups
    signups = NewsletterSignup.objects.all().order_by('-id')[:10]
    unsubscribe_reasons = UnsubscribeReason.objects.all().order_by('-id')[:10]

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

    return render(request, 'northwindapp/latest_signups.html', {
        'signups': signups,
        'stats': stats,
        'unsubscribe_reasons': unsubscribe_reasons
    })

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
        labels = [calendar.month_name[(now.month - i) % 12 or 12] for i in range(6)]
        counts = [NewsletterSignup.objects.filter(created_at__month=(now.month - i) % 12 or 12, created_at__year=now.year).count() for i in range(6)]
        labels.reverse()
        counts.reverse()
    elif filter == 'three_months':
        start_date = now - timedelta(days=91)
        labels = [calendar.month_name[(now.month - i) % 12 or 12] for i in range(3)]
        counts = [NewsletterSignup.objects.filter(created_at__month=(now.month - i) % 12 or 12, created_at__year=now.year).count() for i in range(3)]
        labels.reverse()
        counts.reverse()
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

def unsubscribe_page(request):
    email = request.GET.get('email', '')
    return render(request, 'northwindapp/unsubscribe.html', {'email': email})


def unsubscribe_success(request):
    return render(request, 'northwindapp/unsubscribe_success.html')

@require_POST
def unsubscribe_post(request):
    email = request.POST.get('email')
    reason = request.POST.get('reason', '')

    if not email:
        messages.error(request, 'Email is required.')
        return redirect('unsubscribe_page')

    try:
        deleted_count, _ = NewsletterSignup.objects.filter(email=email).delete()
        if deleted_count == 0:
            messages.error(request, 'Email not found.')
            return redirect('unsubscribe_page')

        UnsubscribeReason.objects.create(email=email, reason=reason)
        return redirect('unsubscribe_success')

    except Exception as e:
        messages.error(request, f'An error occurred: {str(e)}')
        return redirect('unsubscribe_page')
    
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

def sample_report_view(request, report_id):
    # Define the mapping between report IDs and file names
    report_files = {
        'power_curves': 'NE-029-01_powercurve_rev1.pdf',
        'extreme_loads': 'NE-029-02_extreme_rev1.pdf',
        'fatigue_loads': 'NE-029-02_fatigue_rev1.pdf',
    }

    # Get the file name from the mapping
    file_name = report_files.get(report_id)

    if not file_name:
        return HttpResponse(status=404)  # File not found

    # Construct the full path to the report
    report_path = os.path.join(settings.MEDIA_ROOT, 'reports', file_name)

    # Check if the file exists
    if not os.path.exists(report_path):
        return HttpResponse(status=404)

    # Serve the file
    with open(report_path, 'rb') as report_file:
        response = HttpResponse(report_file.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{file_name}"'
        return response

