from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Avg

from apps.resumes.models import Resume
from apps.ats_analyzer.models import ATSReport
from apps.resumes.ai_service import ai_service
from .serializers import ResumeSerializer, ATSReportSerializer


class ResumeViewSet(viewsets.ModelViewSet):
    serializer_class = ResumeSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Resume.objects.filter(user=self.request.user, is_current_version=True).order_by('-updated_at')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def ai_optimize(self, request, pk=None):
        resume = self.get_object()
        try:
            resume_data = {
                'full_name': resume.full_name,
                'domain': resume.domain,
                'skills': resume.skills_raw,
                'work_experience': resume.work_experience_json,
            }
            summary = ai_service.generate_professional_summary(resume_data)
            return Response({'success': True, 'summary': summary})
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=500)


class ATSReportViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ATSReportSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return ATSReport.objects.filter(user=self.request.user).order_by('-created_at')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_summary(request):
    """Generate AI professional summary."""
    data = request.data
    resume_data = {
        'full_name': data.get('full_name', ''),
        'domain': data.get('domain', 'web_dev'),
        'skills': data.get('skills', ''),
        'work_experience': data.get('work_experience', []),
        'years_experience': 0,
        'current_role': '',
    }
    summary = ai_service.generate_professional_summary(resume_data)
    return Response({'summary': summary})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    """Dashboard statistics API."""
    user = request.user
    resumes = Resume.objects.filter(user=user, is_current_version=True)
    reports = ATSReport.objects.filter(user=user)
    
    return Response({
        'total_resumes': resumes.count(),
        'ai_optimized': resumes.filter(ai_optimized=True).count(),
        'avg_ats_score': int(resumes.aggregate(avg=Avg('ats_score'))['avg'] or 0),
        'total_analyses': reports.count(),
        'recent_score': reports.first().overall_score if reports.exists() else None,
    })
