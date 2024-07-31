from django.urls import path, reverse_lazy
from northwindapp import views
from django.contrib.auth import views as auth_views
from django.views.generic import TemplateView
from .views import translate_text
from .views import newsletter_signup
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('', views.index, name='index'),  # Map root URL to index view
    path('translate/', translate_text, name='translate_text'),
    path('contact/', views.contact_view, name='contact'),
    path('privacy-policy/', views.privacy_policy, name='privacy-policy'),
    path('newsletter-signup/', newsletter_signup, name='newsletter_signup'),
    path('success/', TemplateView.as_view(template_name="northwindapp/success.html"), name='success'),  
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('admin-dashboard/', views.admin_dashboard, name='admin-dashboard'),
    path('user-dashboard/', views.user_dashboard, name='user-dashboard'),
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
    path('client/<int:client_id>/delete/', views.delete_client_view, name='delete-client'),
    path('aeroelastic-simulations.html', views.aeroelastic_simulations, name='aeroelastic-simulations'),  # URL for aeroelastic simulations page
    path('certification-support.html', views.certification_support, name='certification-support'),  # URL for certification-support page
    path('control-system.html', views.control_system, name='control-system'),  # URL for control-system page
    path('wind-turbine-design.html', views.wind_turbine_design, name='wind-turbine-design'),  # URL for wind-turbine-design page
    path('design-loads.html', views.design_loads, name='design-loads'),  # URL for design-loads page
    path('power-curve.html', views.power_curve, name='power-curve'), 
    path('upgrade-kit-design.html', views.upgrade_kit_design, name='upgrade-kit-design'), 
    path('wind-tunnel-testing.html', views.wind_tunnel_testing, name='wind-tunnel-testing'), 
    path('flap-development.html', views.flap_development, name='flap-development'), 
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='northwindapp/password-reset-confirm.html',
        success_url=reverse_lazy('password-reset-complete')
    ), name='password-resetc-onfirm'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

