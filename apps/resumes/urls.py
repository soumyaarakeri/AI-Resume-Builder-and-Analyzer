from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('',                              views.dashboard,             name='dashboard'),

    # Resume management
    path('resumes/',                      views.resume_list,           name='resume_list'),
    path('resumes/new/',                  views.resume_builder,        name='resume_builder'),
    path('resumes/<int:pk>/',             views.resume_detail,         name='resume_detail'),
    path('resumes/<int:pk>/edit/',        views.resume_builder,        name='resume_edit'),
    path('resumes/<int:pk>/versions/',    views.resume_versions,       name='resume_versions'),
    path('resumes/<int:pk>/version/create/',  views.create_version,    name='create_version'),
    path('resumes/<int:pk>/version/restore/', views.restore_version,   name='restore_version'),
    path('resumes/<int:pk>/export/pdf/',  views.export_pdf,            name='export_pdf'),
    path('resumes/<int:pk>/ai-optimize/', views.ai_optimize_resume,    name='ai_optimize_resume'),
    path('resumes/<int:pk>/delete/',      views.delete_resume,         name='delete_resume'),

    # Template picker
    path('templates/',                    views.template_picker,       name='template_picker'),
    path('resumes/<int:pk>/template/',    views.template_picker,       name='change_template'),

    # AI features
    path('resumes/<int:pk>/preview-html/',  views.resume_preview_html,   name='resume_preview_html'),
    path('resumes/<int:pk>/auto-ats/',      views.auto_ats_score,        name='auto_ats_score'),
    path('resumes/<int:pk>/cover-letter/',  views.generate_cover_letter, name='generate_cover_letter'),
    path('resumes/<int:pk>/jd-match/',      views.jd_match,              name='jd_match'),

    # ── NEW FEATURES ──────────────────────────────────────────────────────────
    path('resumes/<int:pk>/share/',         views.toggle_share,          name='toggle_share'),
    path('resumes/<int:pk>/interview-prep/',views.interview_prep,        name='interview_prep'),
    path('resumes/<int:pk>/linkedin-import/',views.linkedin_import,      name='linkedin_import'),
    path('resumes/<int:pk>/paste-import/',   views.paste_text_import,    name='paste_text_import'),
    path('admin-dashboard/',                views.admin_dashboard,       name='admin_dashboard'),
]