# user/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser
from django.utils.translation import gettext_lazy as _

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser

    list_display = ('email', 'profile_picture', 'role', 'credibility_score', 'is_active', 'is_staff')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('email', 'role')
    ordering = ('email',)

    fieldsets = (
        (None, {'fields': ('email', 'password', 'profile_picture')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name')}),
        (_('Role info'), {'fields': ('role', 'credibility_score')}),
        (_('Activity & Stats'), {'fields': ('num_reports_pending', 'num_reports_reviewed', 'num_reports_resolved', 'activity', 'settings')}),
        (_('Permissions'), {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'profile_picture', 'role', 'password1', 'password2', 'is_staff', 'is_active')
        }),
    )

    filter_horizontal = ('groups', 'user_permissions',)

# admin.site.site_header = "Incident Reporting Admin"
# admin.site.site_title = "AIU Admin Portal"
# admin.site.index_title = "Welcome to the Admin Dashboard"