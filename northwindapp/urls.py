from django.urls import path, reverse_lazy
from northwindapp import views
from django.contrib.auth import views as auth_views
from django.views.generic import TemplateView
from .views import translate_text
from .views import newsletter_signup
from django.conf import settings
from django.conf.urls.static import static
from .views import reactivate_client_view
from .views import delete_client_view
from .views import newsletter_signup, unsubscribe_post, latest_newsletter_signups, download_signups_pdf, signup_stats, unsubscribe_success, unsubscribe_page
from .views import generate_pdf
from .views import delete_unsubscribe_reason,  user_report_download
from django.urls import path
from .views import log_view

urlpatterns = [
    path('', views.index, name='index'),  # Map root URL to index view
    path('translate/', translate_text, name='translate_text'),
    path('contact/', views.contact_view, name='contact'),
    path('newsletter-signup/', newsletter_signup, name='newsletter_signup'),
    path('unsubscribe/', unsubscribe_page, name='unsubscribe_page'),
    path('logs/', log_view, name='log_view'),
    path('unsubscribe/submit/', unsubscribe_post, name='unsubscribe_post'),
    path('unsubscribe/success/', unsubscribe_success, name='unsubscribe_success'),
    path('success/', TemplateView.as_view(template_name="northwindapp/success.html"), name='success'),  
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('admin-dashboard/', views.admin_dashboard, name='admin-dashboard'),
    path('latest-signups/', latest_newsletter_signups, name='latest-newsletter-signups'),
    path('add_newsletter_signup/', views.add_newsletter_signup, name='add_newsletter_signup'),
    path('delete_newsletter_signup/', views.delete_newsletter_signup, name='delete_newsletter_signup'),
    path('download-signups-pdf/', download_signups_pdf, name='download_signups_pdf'),
    path('api/newsletter_signups/', signup_stats, name='signup_stats'),
    path('delete/<int:id>/', delete_unsubscribe_reason, name='delete_unsubscribe_reason'),
    path('generate-pdf/', generate_pdf, name='generate_pdf'),
    path('user-dashboard/', views.user_dashboard, name='user-dashboard'),
    path('download-report/<int:report_id>/', user_report_download, name='user_report_download'),
    path('password/change/', auth_views.PasswordChangeView.as_view(template_name='northwindapp/password-change.html', success_url='/password/change/done/'), name='password-change'),
    path('password/change/done/', auth_views.PasswordChangeDoneView.as_view(template_name='northwindapp/password-change-done.html'), name='password-change-done'),
    path('password/reset/', auth_views.PasswordResetView.as_view(template_name='northwindapp/password-reset.html'), name='password-reset'),
    path('password/reset/confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='northwindapp/password-reset-confirm.html'), name='password-reset-confirm'),
    path('password/reset/complete/', auth_views.PasswordResetCompleteView.as_view(template_name='northwindapp/password-reset-complete.html'), name='password-reset-complete'),
    path('create-client/', views.create_client_view, name='create-client'),  # URL for creating clients
    path('client/<int:client_id>/', views.client_detail_view, name='client-detail'),
    path('report/<int:report_id>/edit/', views.edit_report_view, name='edit-report'),
    path('report/<int:report_id>/download/', views.download_report_view, name='download-report'),
    path('report/<int:report_id>/delete/', views.delete_report_view, name='delete-report'),
    path('client/<int:client_id>/deactivate/', views.deactivate_client_view, name='deactivate-client'),
    path('reactivate-client/<int:client_id>/', reactivate_client_view, name='reactivate-client'),
    path('client/delete/<int:client_id>/', delete_client_view, name='delete-client'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='northwindapp/password-reset-confirm.html',
        success_url=reverse_lazy('password-reset-complete')
    ), name='password-resetc-onfirm'),
 path('report/<str:report_id>/', views.sample_report_view, name='sample_report_view'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

