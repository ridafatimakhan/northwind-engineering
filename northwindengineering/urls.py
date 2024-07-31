"""
URL configuration for northwindengineering project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from northwindapp import views
from northwindapp.views import client_password_change
from northwindapp.views import client_detail_view, delete_client_view 
from northwindapp.views import client_password_reset
from django.contrib.auth import views as auth_views
from northwindapp.views import contact_view
from django.views.generic import TemplateView




urlpatterns = [
    path('admin/', admin.site.urls),
    path('northwindapp/', include('northwindapp.urls')),
    path('', views.index, name='index'),  # Adjust this if needed
    path('login/', views.login_view, name='login'),  # URL for login view
    path('logout/', views.logout_view, name='logout'),  # URL for logout view
    path('newsletter/', include('northwindapp.urls')),  # Include your app's URLs
    path('admin-dashboard/', views.admin_dashboard, name='admin-dashboard'),  # URL for admin dashboard
    path('create-client/', views.create_client_view, name='create-client'),  # URL for creating clients
    path('user-dashboard/', views.user_dashboard, name='user-dashboard'),  # URL for user dashboard
    path('password/change/', views.client_password_change, name='password-change'),  # URL for changing client password
    path('client/<int:client_id>/', views.client_detail_view, name='client-detail'),  # URL for client detail view
    path('client/<int:client_id>/delete/', views.delete_client_view, name='delete-client'),  # URL for deleting client
    path('', include('northwindapp.urls')),  
    path('password/reset/', auth_views.PasswordResetView.as_view(
        template_name='northwindapp/password-reset.html',
        email_template_name='northwindapp/password-reset-email.html',
        subject_template_name='northwindapp/password-reset-subject.txt'
    ), name='password_reset'),
    
    path('password/reset/confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='northwindapp/password-reset-confirm.html'
    ), name='password_reset_confirm'),
    
    path('password/reset/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='northwindapp/password-reset-complete.html'
    ), name='password_reset_complete'),
    path('password/reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='northwindapp/password-reset-done.html'
    ), name='password_reset_done'),
    path('password/reset/', client_password_reset, name='client_password_reset'),
    path('contact/', contact_view, name='contact'),
    path('success/', TemplateView.as_view(template_name="success.html"), name='success'),  # Add a success page

]


