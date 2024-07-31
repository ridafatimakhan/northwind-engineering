from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

# Register your models here.

class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('phone_number', 'address', 'date_of_birth', 'user_type', 'full_name')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('email', 'phone_number', 'address', 'date_of_birth', 'user_type', 'full_name')}),
    )
    list_display = ('email', 'full_name', 'is_staff', 'is_active', 'user_type')
    search_fields = ( 'email', 'full_name')
    ordering = ('email',)  # Use 'email' as an example; replace with your preferred field

admin.site.register(CustomUser, CustomUserAdmin)
