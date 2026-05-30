from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'first_name', 'last_name', 'subscription_plan', 'date_joined')
    list_filter = ('subscription_plan', 'is_active', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('CareerForge Profile', {'fields': ('bio', 'job_title', 'location', 'phone', 'linkedin_url', 'github_url', 'portfolio_url', 'subscription_plan')}),
    )
