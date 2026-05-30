from django.contrib import admin
from .models import ATSReport

@admin.register(ATSReport)
class ATSReportAdmin(admin.ModelAdmin):
    list_display = ('user', 'job_title', 'overall_score', 'keyword_match_percentage', 'created_at')
    list_filter = ('overall_score', 'file_type')
    search_fields = ('user__username', 'job_title', 'company_name')
