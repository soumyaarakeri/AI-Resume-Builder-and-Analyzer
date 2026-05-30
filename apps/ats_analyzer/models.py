from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class ATSReport(models.Model):
    """Comprehensive ATS Analysis Report."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ats_reports')
    
    # Input
    uploaded_file = models.FileField(upload_to='ats_uploads/', null=True, blank=True)
    resume_text = models.TextField(blank=True)
    job_description = models.TextField()
    job_title = models.CharField(max_length=200, blank=True)
    company_name = models.CharField(max_length=200, blank=True)
    
    # Scores
    overall_score = models.IntegerField(default=0)
    keyword_score = models.IntegerField(default=0)
    format_score = models.IntegerField(default=0)
    content_score = models.IntegerField(default=0)
    readability_score = models.IntegerField(default=0)
    
    # Analysis results
    keyword_match_percentage = models.FloatField(default=0.0)
    matched_keywords = models.JSONField(default=list)
    missing_keywords = models.JSONField(default=list)
    missing_sections = models.JSONField(default=list)
    improvement_suggestions = models.JSONField(default=list)
    strengths = models.JSONField(default=list)
    score_breakdown = models.JSONField(default=dict)
    
    # Metadata
    file_type = models.CharField(max_length=10, blank=True)
    word_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'ATS Report'
        verbose_name_plural = 'ATS Reports'
    
    def __str__(self):
        return f"ATS Report - {self.user.username} - {self.overall_score}/100 - {self.created_at.strftime('%Y-%m-%d')}"
    
    @property
    def score_color(self):
        if self.overall_score >= 80:
            return 'green'
        elif self.overall_score >= 60:
            return 'yellow'
        else:
            return 'red'
    
    @property
    def score_label(self):
        if self.overall_score >= 80:
            return 'Excellent'
        elif self.overall_score >= 70:
            return 'Good'
        elif self.overall_score >= 55:
            return 'Fair'
        else:
            return 'Needs Work'


class ATSEnhancement(models.Model):
    """AI-generated resume enhancements and YouTube resources for an ATS report."""
    report = models.OneToOneField(ATSReport, on_delete=models.CASCADE, related_name='enhancement')
    
    # AI detailed fix suggestions
    ai_resume_fixes = models.JSONField(default=list)   # [{section, issue, fix, example}]
    ai_rewritten_summary = models.TextField(blank=True)
    ai_missing_keywords_usage = models.JSONField(default=list)  # [{keyword, how_to_use}]
    
    # YouTube resources
    youtube_resources = models.JSONField(default=list)  # [{title, url, reason, thumbnail}]
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Enhancement for Report #{self.report.pk}"
