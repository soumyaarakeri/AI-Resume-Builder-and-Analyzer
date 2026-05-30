from django.db import models
from django.contrib.auth import get_user_model
import json
import uuid  # add at top if not there

User = get_user_model()


class Resume(models.Model):
    TEMPLATE_CHOICES = [
        ('tech_modern',          'Tech Modern'),
        ('tech_minimal',         'Tech Minimal'),
        ('data_science',         'Data Scientist'),
        ('devops_cloud',         'DevOps / Cloud'),
        ('finance_executive',    'Finance Executive'),
        ('mba_consulting',       'MBA / Consulting'),
        ('startup_growth',       'Startup / Growth'),
        ('creative_portfolio',   'Creative Portfolio'),
        ('marketing_digital',    'Digital Marketing'),
        ('healthcare_clinical',  'Healthcare / Clinical'),
        ('academic_research',    'Academic / Research'),
        ('classic_professional', 'Classic Professional'),
        ('executive_premium',    'Executive Premium'),
    ]
    DOMAIN_CHOICES = [
        ('web_dev',       'Web Development'),
        ('data_science',  'Data Science & ML'),
        ('devops',        'DevOps & Cloud'),
        ('cybersecurity', 'Cybersecurity'),
        ('finance',       'Finance & Banking'),
        ('mba',           'MBA & Management'),
        ('marketing',     'Digital Marketing'),
        ('design',        'UI/UX Design'),
        ('healthcare',    'Healthcare & Clinical'),
        ('research',      'Academic & Research'),
    ]
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('archived', 'Archived'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resumes')
    title = models.CharField(max_length=200)
    template = models.CharField(max_length=20, choices=TEMPLATE_CHOICES, default='classic_professional')
    domain = models.CharField(max_length=30, choices=DOMAIN_CHOICES, default='web_dev')
    accent_color = models.CharField(max_length=7, default='#6366f1')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')

    # Personal Info
    full_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=100, blank=True)
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)

    # Content - stored as JSON
    professional_summary = models.TextField(blank=True)
    skills_raw = models.TextField(blank=True, help_text='Comma-separated skills')
    work_experience_json = models.JSONField(default=list, blank=True)
    education_json = models.JSONField(default=list, blank=True)
    projects_json = models.JSONField(default=list, blank=True)
    certifications_json = models.JSONField(default=list, blank=True)
    awards_json = models.JSONField(default=list, blank=True)

    # AI Optimization
    ai_optimized = models.BooleanField(default=False)
    ai_optimized_at = models.DateTimeField(null=True, blank=True)
    ats_score = models.IntegerField(default=0)
    optimization_suggestions = models.JSONField(default=list, blank=True)

    # Meta
    version_number = models.IntegerField(default=1)
    is_current_version = models.BooleanField(default=True)
    parent_resume = models.ForeignKey(
        'self', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='versions'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Public sharing
    share_token = models.UUIDField(default=uuid.uuid4, unique=True, null=True, blank=True)
    is_public   = models.BooleanField(default=False)

    class Meta:
        ordering = ['-updated_at']
        verbose_name = 'Resume'
        verbose_name_plural = 'Resumes'

    def __str__(self):
        return f"{self.title} (v{self.version_number}) - {self.user.username}"

    @property
    def skills_list(self):
        if self.skills_raw:
            return [s.strip() for s in self.skills_raw.split(',') if s.strip()]
        return []

    @property
    def completion_percentage(self):
        """Calculate profile completion percentage."""
        fields = [
            bool(self.professional_summary),
            bool(self.skills_raw),
            bool(self.work_experience_json),
            bool(self.education_json),
            bool(self.full_name),
            bool(self.email),
            bool(self.phone),
            bool(self.location),
        ]
        return int((sum(fields) / len(fields)) * 100)

    def get_all_versions(self):
        """Get all versions of this resume."""
        root = self.parent_resume or self
        return Resume.objects.filter(
            models.Q(id=root.id) | models.Q(parent_resume=root)
        ).order_by('version_number')

    def create_new_version(self):
        """Create a new version based on this resume."""
        all_versions = self.get_all_versions()
        max_version = max(v.version_number for v in all_versions)
        root = self.parent_resume or self

        new_resume = Resume.objects.create(
            user=self.user,
            title=self.title,
            template=self.template,
            domain=self.domain,
            accent_color=self.accent_color,
            full_name=self.full_name,
            email=self.email,
            phone=self.phone,
            location=self.location,
            linkedin_url=self.linkedin_url,
            github_url=self.github_url,
            portfolio_url=self.portfolio_url,
            professional_summary=self.professional_summary,
            skills_raw=self.skills_raw,
            work_experience_json=self.work_experience_json,
            education_json=self.education_json,
            projects_json=self.projects_json,
            certifications_json=self.certifications_json,
            version_number=max_version + 1,
            parent_resume=root,
            is_current_version=True,
            status='draft',
        )
        # Mark all other versions as not current
        Resume.objects.filter(
            models.Q(id=root.id) | models.Q(parent_resume=root)
        ).exclude(id=new_resume.id).update(is_current_version=False)
        return new_resume


