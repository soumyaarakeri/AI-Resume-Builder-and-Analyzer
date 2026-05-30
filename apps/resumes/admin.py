from django.contrib import admin
from .models import Resume

@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'template', 'domain', 'ai_optimized', 'ats_score', 'version_number', 'updated_at')
    list_filter = ('template', 'domain', 'ai_optimized', 'status')
    search_fields = ('title', 'user__username', 'full_name')
    readonly_fields = ('created_at', 'updated_at')
