from rest_framework import serializers
from apps.resumes.models import Resume
from apps.ats_analyzer.models import ATSReport


class ResumeSerializer(serializers.ModelSerializer):
    completion_percentage = serializers.ReadOnlyField()
    skills_list = serializers.ReadOnlyField()
    
    class Meta:
        model = Resume
        fields = [
            'id', 'title', 'template', 'domain', 'accent_color', 'status',
            'full_name', 'email', 'phone', 'location', 'linkedin_url',
            'github_url', 'professional_summary', 'skills_raw', 'skills_list',
            'work_experience_json', 'education_json', 'projects_json',
            'certifications_json', 'ai_optimized', 'ats_score',
            'version_number', 'completion_percentage',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'ai_optimized']


class ATSReportSerializer(serializers.ModelSerializer):
    score_label = serializers.ReadOnlyField()
    
    class Meta:
        model = ATSReport
        fields = [
            'id', 'job_title', 'company_name', 'overall_score', 'keyword_score',
            'format_score', 'content_score', 'keyword_match_percentage',
            'matched_keywords', 'missing_keywords', 'missing_sections',
            'improvement_suggestions', 'strengths', 'score_breakdown',
            'score_label', 'word_count', 'created_at'
        ]
