from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from apps.resumes import views as resume_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),
    path('accounts/', include('apps.accounts.urls')),
    path('dashboard/', include('apps.resumes.urls')),
    path('ats/', include('apps.ats_analyzer.urls')),
    path('api/', include('apps.api.urls')),

    # ── NEW ───────────────────────────────────────────────────────────────────
    # Public resume share page (no login required)
    path('r/<str:token>/', resume_views.public_resume, name='public_resume'),
    # Admin analytics dashboard (staff only)
    path('cf-admin/', resume_views.admin_dashboard, name='admin_dashboard'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)