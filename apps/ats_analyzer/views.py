from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .models import ATSReport
from .analyzer import extract_text_from_pdf, extract_text_from_docx, calculate_ats_score
from .enhancement_service import generate_enhancements


@login_required
def ats_analyzer(request):
    recent_reports = ATSReport.objects.filter(user=request.user).order_by('-created_at')[:5]

    if request.method == 'POST':
        job_description      = request.POST.get('job_description', '').strip()
        job_title            = request.POST.get('job_title', '').strip()
        company_name         = request.POST.get('company_name', '').strip()
        resume_text_manual   = request.POST.get('resume_text', '').strip()

        if not job_description:
            messages.error(request, 'Please provide a job description.')
            return redirect('ats_analyzer')

        resume_text  = ''
        uploaded_file = request.FILES.get('resume_file')

        if uploaded_file:
            import io
            file_name    = uploaded_file.name.lower()
            file_content = uploaded_file.read()
            if file_name.endswith('.pdf'):
                resume_text = extract_text_from_pdf(io.BytesIO(file_content))
                file_type   = 'PDF'
            elif file_name.endswith(('.docx', '.doc')):
                resume_text = extract_text_from_docx(io.BytesIO(file_content))
                file_type   = 'DOCX'
            else:
                try:
                    resume_text = file_content.decode('utf-8')
                    file_type   = 'TXT'
                except Exception:
                    messages.error(request, 'Unsupported file format. Please upload PDF, DOCX, or TXT.')
                    return redirect('ats_analyzer')
        elif resume_text_manual:
            resume_text = resume_text_manual
            file_type   = 'TEXT'
        else:
            messages.error(request, 'Please upload a resume file or paste resume text.')
            return redirect('ats_analyzer')

        if not resume_text.strip():
            messages.error(request, 'Could not extract text from the resume. Try another format.')
            return redirect('ats_analyzer')

        analysis = calculate_ats_score(resume_text, job_description)
        if 'error' in analysis:
            messages.error(request, analysis['error'])
            return redirect('ats_analyzer')

        report = ATSReport.objects.create(
            user=request.user,
            resume_text=resume_text[:10000],
            job_description=job_description,
            job_title=job_title,
            company_name=company_name,
            overall_score=analysis['overall_score'],
            keyword_score=analysis['keyword_score'],
            format_score=analysis['format_score'],
            content_score=analysis['content_score'],
            readability_score=analysis.get('section_score', 0),
            keyword_match_percentage=analysis['keyword_match_percentage'],
            matched_keywords=analysis['matched_keywords'],
            missing_keywords=analysis['missing_keywords'],
            missing_sections=analysis['missing_sections'],
            improvement_suggestions=analysis['improvement_suggestions'],
            strengths=analysis['strengths'],
            score_breakdown=analysis['score_breakdown'],
            file_type=file_type,
            word_count=analysis.get('word_count', 0),
        )

        if uploaded_file:
            uploaded_file.seek(0)
            report.uploaded_file.save(uploaded_file.name, uploaded_file)

        # ── Generate AI enhancements + YouTube resources ──────────────
        try:
            generate_enhancements(report)
        except Exception as e:
            print(f"[ATS] Enhancement generation error: {e}")

        messages.success(request, f'✅ Analysis complete! Your ATS score: {report.overall_score}/100')
        return redirect('ats_results', pk=report.pk)

    return render(request, 'ats/analyzer.html', {
        'recent_reports': recent_reports,
        'active_page': 'ats',
    })


@login_required
def ats_results(request, pk):
    report       = get_object_or_404(ATSReport, pk=pk, user=request.user)
    all_reports  = ATSReport.objects.filter(user=request.user).order_by('-created_at')[:10]

    # Get or generate enhancement
    enhancement = getattr(report, 'enhancement', None)
    if not enhancement:
        try:
            enhancement = generate_enhancements(report)
        except Exception as e:
            print(f"[ATS] Enhancement error: {e}")

    return render(request, 'ats/results.html', {
        'report':      report,
        'enhancement': enhancement,
        'all_reports': all_reports,
        'active_page': 'ats',
    })


@login_required
def ats_history(request):
    reports = ATSReport.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'ats/history.html', {
        'reports':     reports,
        'active_page': 'ats',
    })


@login_required
@require_http_methods(["POST"])
def delete_report(request, pk):
    report = get_object_or_404(ATSReport, pk=pk, user=request.user)
    report.delete()
    messages.success(request, 'Report deleted.')
    return redirect('ats_history')


@login_required
def regenerate_enhancement(request, pk):
    """Force-regenerate AI enhancements for a report."""
    report = get_object_or_404(ATSReport, pk=pk, user=request.user)
    try:
        generate_enhancements(report)
        messages.success(request, '✅ AI suggestions regenerated!')
    except Exception as e:
        messages.error(request, f'Could not regenerate: {e}')
    return redirect('ats_results', pk=pk)
