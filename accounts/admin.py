from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class SportFlexUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'created_at')
    fieldsets = UserAdmin.fieldsets + (
        ('Informations SportFlex', {
            'fields': ('phone_number', 'address', 'city', 'postal_code', 'country', 'birth_date', 'avatar')
        }),
    )
