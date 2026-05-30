from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'resumes', views.ResumeViewSet, basename='resume')
router.register(r'ats-reports', views.ATSReportViewSet, basename='ats-report')

urlpatterns = [
    path('', include(router.urls)),
    path('generate-summary/', views.generate_summary, name='api_generate_summary'),
    path('dashboard-stats/', views.dashboard_stats, name='api_dashboard_stats'),
]
