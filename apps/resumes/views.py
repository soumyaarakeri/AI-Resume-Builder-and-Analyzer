"""
Resume Views — CareerForge AI
Dashboard, builder, detail, versions, export, AI optimize.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.db.models import Avg
from django.template.loader import render_to_string
import json
import difflib
import uuid
from datetime import datetime

from .models import Resume
try:
    from .ai_service import ai_service
except Exception:
    ai_service = None
from .pdf_generator import generate_resume_pdf
from .template_registry import get_all_templates, get_all_themes, DOMAIN_LABELS, COLOR_THEMES, TEMPLATES
from apps.ats_analyzer.models import ATSReport


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────────────────────────────────────
@login_required
def dashboard(request):
    resumes      = Resume.objects.filter(user=request.user, is_current_version=True)
    ats_analyses = ATSReport.objects.filter(user=request.user).order_by('-created_at')[:5]
    avg_score    = resumes.aggregate(avg=Avg('ats_score'))['avg'] or 0
    stats = {
        'total_resumes':   resumes.count(),
        'ai_optimized':    resumes.filter(ai_optimized=True).count(),
        'avg_ats_score':   int(avg_score),
        'total_analyses':  ATSReport.objects.filter(user=request.user).count(),
    }
    return render(request, 'dashboard/index.html', {
        'resumes':       resumes.order_by('-updated_at'),
        'ats_analyses':  ats_analyses,
        'stats':         stats,
        'active_page':   'dashboard',
    })


# ─────────────────────────────────────────────────────────────────────────────
# Resume List
# ─────────────────────────────────────────────────────────────────────────────
@login_required
def resume_list(request):
    resumes = Resume.objects.filter(user=request.user, is_current_version=True).order_by('-updated_at')
    return render(request, 'resumes/list.html', {
        'resumes':     resumes,
        'active_page': 'resumes',
    })


# ─────────────────────────────────────────────────────────────────────────────
# Resume Builder (create or edit)
# ─────────────────────────────────────────────────────────────────────────────
@login_required
def resume_builder(request, pk=None):
    resume = None
    if pk:
        resume = get_object_or_404(Resume, pk=pk, user=request.user)

    if request.method == 'GET' and not pk:
        tmpl_key  = request.GET.get('template')
        theme_key = request.GET.get('theme')
        if tmpl_key:
            themes = get_all_themes()
            theme  = themes.get(theme_key, {})
            request.session['pending_template']     = tmpl_key
            request.session['pending_accent_color'] = theme.get('primary', '#6366f1')

    if request.method == 'POST':
        data = request.POST
        if not resume:
            resume = Resume(user=request.user)

        resume.title        = data.get('title', 'My Resume')
        resume.template     = data.get('template', 'tech')
        resume.domain       = data.get('domain', 'web_dev')
        resume.accent_color = data.get('accent_color', '#6366f1')
        resume.full_name    = data.get('full_name', '')
        resume.email        = data.get('email', '')
        resume.phone        = data.get('phone', '')
        resume.location     = data.get('location', '')
        resume.linkedin_url = data.get('linkedin_url', '')
        resume.github_url   = data.get('github_url', '')
        resume.portfolio_url= data.get('portfolio_url', '')
        resume.professional_summary = data.get('professional_summary', '')
        resume.skills_raw   = data.get('skills_raw', '')

        def safe_json(key, default=None):
            try:
                return json.loads(data.get(key, '[]'))
            except Exception:
                return default or []

        resume.work_experience_json  = safe_json('work_experience_json')
        resume.education_json        = safe_json('education_json')
        resume.projects_json         = safe_json('projects_json')
        resume.certifications_json   = safe_json('certifications_json')
        resume.languages_json        = safe_json('languages_json')
        resume.status = 'active'

        # Handle photo upload
        photo = request.FILES.get('photo')
        if photo:
            resume.photo = photo
        elif request.POST.get('remove_photo') == '1':
            if resume.photo:
                resume.photo.delete(save=False)
            resume.photo = None
        resume.save()

        messages.success(request, f'✅ Resume "{resume.title}" saved successfully!')
        return redirect('resume_detail', pk=resume.pk)

    return render(request, 'resumes/builder.html', {
        'resume':           resume,
        'template_choices': Resume.TEMPLATE_CHOICES,
        'domain_choices':   Resume.DOMAIN_CHOICES,
        'all_templates':    get_all_templates(),
        'all_themes':       get_all_themes(),
        'domain_labels':    DOMAIN_LABELS,
        'active_page':      'builder',
    })


# ─────────────────────────────────────────────────────────────────────────────
# Resume Detail
# ─────────────────────────────────────────────────────────────────────────────
@login_required
def resume_detail(request, pk):
    resume       = get_object_or_404(Resume, pk=pk, user=request.user)
    all_versions = resume.get_all_versions()
    return render(request, 'resumes/detail.html', {
        'resume':       resume,
        'all_versions': all_versions,
        'active_page':  'resumes',
    })


# ─────────────────────────────────────────────────────────────────────────────
# Version Control
# ─────────────────────────────────────────────────────────────────────────────
@login_required
def resume_versions(request, pk):
    resume       = get_object_or_404(Resume, pk=pk, user=request.user)
    all_versions = resume.get_all_versions()
    diff_result  = None

    compare_a = request.GET.get('compare_a')
    compare_b = request.GET.get('compare_b')

    if compare_a and compare_b:
        try:
            ver_a      = get_object_or_404(Resume, pk=compare_a, user=request.user)
            ver_b      = get_object_or_404(Resume, pk=compare_b, user=request.user)
            text_a     = _resume_to_text(ver_a)
            text_b     = _resume_to_text(ver_b)
            diff_lines = list(difflib.unified_diff(
                text_a.splitlines(keepends=True),
                text_b.splitlines(keepends=True),
                fromfile=f"v{ver_a.version_number}",
                tofile=f"v{ver_b.version_number}",
                lineterm='',
            ))
            diff_result = {
                'ver_a':     ver_a,
                'ver_b':     ver_b,
                'diff':      diff_lines,
                'diff_html': _diff_to_html(diff_lines),
            }
        except Exception as e:
            messages.error(request, f'Could not compare versions: {e}')

    return render(request, 'resumes/versions.html', {
        'resume':       resume,
        'all_versions': all_versions,
        'diff_result':  diff_result,
        'active_page':  'resumes',
    })


def _resume_to_text(resume):
    lines = [
        f"Name: {resume.full_name}",
        f"Email: {resume.email}",
        f"Phone: {resume.phone}",
        f"Location: {resume.location}",
        "",
        "PROFESSIONAL SUMMARY:",
        resume.professional_summary or "(empty)",
        "",
        "SKILLS:",
        resume.skills_raw or "(empty)",
        "",
        "WORK EXPERIENCE:",
    ]
    for exp in resume.work_experience_json:
        lines.append(f"  {exp.get('title','')} at {exp.get('company','')}")
        lines.append(f"  {exp.get('start_date','')} – {exp.get('end_date','Present')}")
        for b in exp.get('bullets', []):
            lines.append(f"    • {b}")
    lines.append("")
    lines.append("EDUCATION:")
    for edu in resume.education_json:
        lines.append(f"  {edu.get('degree','')} — {edu.get('institution','')}")
    lines.append("")
    lines.append("PROJECTS:")
    for proj in resume.projects_json:
        lines.append(f"  {proj.get('name','')} [{proj.get('technologies','')}]")
    return "\n".join(lines)


def _diff_to_html(diff_lines):
    html = []
    for line in diff_lines:
        esc = line.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
        if line.startswith('+') and not line.startswith('+++'):
            html.append(f'<div class="diff-add">{esc}</div>')
        elif line.startswith('-') and not line.startswith('---'):
            html.append(f'<div class="diff-remove">{esc}</div>')
        elif line.startswith('@@'):
            html.append(f'<div class="diff-info">{esc}</div>')
        else:
            html.append(f'<div class="diff-context">{esc}</div>')
    return "\n".join(html)


@login_required
def create_version(request, pk):
    resume      = get_object_or_404(Resume, pk=pk, user=request.user)
    new_version = resume.create_new_version()
    messages.success(request, f'📋 Version {new_version.version_number} created!')
    return redirect('resume_builder', pk=new_version.pk)


@login_required
def restore_version(request, pk):
    resume      = get_object_or_404(Resume, pk=pk, user=request.user)
    new_version = resume.create_new_version()
    messages.success(request, f'♻️ Restored v{resume.version_number} as v{new_version.version_number}')
    return redirect('resume_versions', pk=new_version.pk)


# ─────────────────────────────────────────────────────────────────────────────
# PDF Export
# ─────────────────────────────────────────────────────────────────────────────
@login_required
def export_pdf(request, pk):
    resume   = get_object_or_404(Resume, pk=pk, user=request.user)
    template = request.GET.get('template', resume.template)
    try:
        pdf_bytes = generate_resume_pdf(resume, template)
        filename  = ''.join(
            c if c.isalnum() or c in ('-','_',' ') else '_'
            for c in f"{resume.full_name or 'resume'}_{resume.title}"
        )
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}.pdf"'
        return response
    except Exception as e:
        messages.error(request, f'PDF export failed: {e}')
        return redirect('resume_detail', pk=pk)


@login_required
def resume_pdf_preview(request, pk):
    """Standalone full-page resume view — visited by Playwright to render PDF."""
    resume  = get_object_or_404(Resume, pk=pk, user=request.user)
    partial = _PARTIAL.get(resume.template, 'resumes/partials/classic_professional.html')
    return render(request, 'resumes/pdf_preview.html', {
        'resume':  resume,
        'partial': partial,
    })


# ─────────────────────────────────────────────────────────────────────────────
# Delete Resume
# ─────────────────────────────────────────────────────────────────────────────
@login_required
@require_http_methods(["POST"])
def delete_resume(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    title  = resume.title
    resume.delete()
    messages.success(request, f'🗑️ Resume "{title}" deleted.')
    return redirect('resume_list')


# ─────────────────────────────────────────────────────────────────────────────
# Template Picker
# ─────────────────────────────────────────────────────────────────────────────
RESUME_TEMPLATES = [
    {'id': 'tech',      'name': 'Tech',      'description': 'Clean, modern layout ideal for software engineers.',    'color': 'indigo', 'icon': '💻', 'tags': ['Developer', 'Engineer', 'Data Science']},
    {'id': 'corporate', 'name': 'Corporate', 'description': 'Professional and structured for business roles.',        'color': 'blue',   'icon': '🏢', 'tags': ['Finance', 'MBA', 'Management']},
    {'id': 'minimal',   'name': 'Minimal',   'description': 'Simple and elegant — lets your content speak.',         'color': 'gray',   'icon': '✨', 'tags': ['Any Role', 'Clean', 'ATS-Friendly']},
    {'id': 'creative',  'name': 'Creative',  'description': 'Bold and distinctive for design and creative fields.',  'color': 'purple', 'icon': '🎨', 'tags': ['Design', 'Marketing', 'Media']},
    {'id': 'modern',    'name': 'Modern',    'description': 'Contemporary style with strong visual hierarchy.',      'color': 'teal',   'icon': '🚀', 'tags': ['All Industries', 'Leadership', 'Versatile']},
]


@login_required
def template_picker(request, pk=None):
    resume = None
    if pk:
        resume = get_object_or_404(Resume, pk=pk, user=request.user)

    selected_template = request.GET.get('template')
    selected_theme    = request.GET.get('theme')

    if selected_template and resume:
        resume.template = selected_template
        if selected_theme:
            themes = get_all_themes()
            theme  = themes.get(selected_theme, {})
            resume.accent_color = theme.get('primary', resume.accent_color)
        resume.save()
        messages.success(request, f'✅ Template changed to {selected_template.title()}!')
        return redirect('resume_detail', pk=resume.pk)

    if selected_template and not resume:
        return redirect(f'/dashboard/resumes/new/?template={selected_template}&theme={selected_theme or ""}')

    return render(request, 'resumes/template_picker.html', {
        'templates':     RESUME_TEMPLATES,
        'resume':        resume,
        'resume_pk':     pk or 'new',
        'all_templates': get_all_templates(),
        'all_themes':    get_all_themes(),
        'domain_labels': DOMAIN_LABELS,
        'template_json': __import__('json').dumps({
            k: {'label': v.get('label', k), 'themes': v.get('themes', [])}
            for k, v in get_all_templates().items()
        }),
        'theme_json': __import__('json').dumps({
            k: {'label': v.get('label', k), 'primary': v.get('primary', '#6366f1')}
            for k, v in get_all_themes().items()
        }),
    })


# ─────────────────────────────────────────────────────────────────────────────
# Live Preview
# ─────────────────────────────────────────────────────────────────────────────
_PARTIAL = {
    'tech_modern':          'resumes/partials/tech_modern.html',
    'tech_minimal':         'resumes/partials/tech_minimal.html',
    'data_science':         'resumes/partials/data_science.html',
    'devops_cloud':         'resumes/partials/devops_cloud.html',
    'finance_executive':    'resumes/partials/finance_executive.html',
    'mba_consulting':       'resumes/partials/mba_consulting.html',
    'startup_growth':       'resumes/partials/startup_growth.html',
    'creative_portfolio':   'resumes/partials/creative_portfolio.html',
    'marketing_digital':    'resumes/partials/marketing_digital.html',
    'healthcare_clinical':  'resumes/partials/healthcare_clinical.html',
    'academic_research':    'resumes/partials/academic_research.html',
    'executive_premium':    'resumes/partials/executive_premium.html',
    'classic_professional': 'resumes/partials/classic_professional.html',
    'tech':      'resumes/partials/tech_modern.html',
    'corporate': 'resumes/partials/classic_professional.html',
    'minimal':   'resumes/partials/tech_minimal.html',
    'creative':  'resumes/partials/creative_portfolio.html',
    'modern':    'resumes/partials/startup_growth.html',
}


@login_required
@require_http_methods(["POST"])
def resume_preview_html(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    data   = request.POST

    def safe_json(key, fallback):
        try:
            v = data.get(key)
            return json.loads(v) if v else fallback
        except Exception:
            return fallback

    class P:
        pass

    p = P()
    p.pk                   = resume.pk
    p.full_name            = data.get('full_name',            resume.full_name            or '')
    p.email                = data.get('email',                resume.email                or '')
    p.phone                = data.get('phone',                resume.phone                or '')
    p.location             = data.get('location',             resume.location             or '')
    p.linkedin_url         = data.get('linkedin_url',         resume.linkedin_url         or '')
    p.github_url           = data.get('github_url',           resume.github_url           or '')
    p.portfolio_url        = data.get('portfolio_url',        resume.portfolio_url        or '')
    p.professional_summary = data.get('professional_summary', resume.professional_summary or '')
    p.skills_raw           = data.get('skills_raw',           resume.skills_raw           or '')
    p.template             = data.get('template',             resume.template)            or 'classic_professional'
    p.accent_color         = data.get('accent_color',         resume.accent_color)        or '#6366f1'
    p.domain               = data.get('domain',               resume.domain               or '')
    p.work_experience_json = safe_json('work_experience_json', resume.work_experience_json or [])
    p.education_json       = safe_json('education_json',       resume.education_json       or [])
    p.projects_json        = safe_json('projects_json',        resume.projects_json        or [])
    p.certifications_json  = safe_json('certifications_json',  resume.certifications_json  or [])
    p.languages_json       = safe_json('languages_json',        resume.languages_json        or [])
    p.photo                = None
    p.skills_list          = [s.strip() for s in p.skills_raw.split(',') if s.strip()]
    p.get_domain_display   = lambda: dict(getattr(Resume, 'DOMAIN_CHOICES', [])).get(p.domain, p.domain)
    p.get_template_display = lambda: dict(getattr(Resume, 'TEMPLATE_CHOICES', [])).get(p.template, p.template)

    partial = _PARTIAL.get(p.template, 'resumes/partials/classic_professional.html')
    html    = render_to_string(partial, {'resume': p}, request=request)
    return HttpResponse(html)


# ─────────────────────────────────────────────────────────────────────────────
# AI Optimize  ── now uses Groq
# ─────────────────────────────────────────────────────────────────────────────
@login_required
@require_http_methods(["POST"])
def ai_optimize_resume(request, pk):
    from .groq_client import chat, chat_json
    resume = get_object_or_404(Resume, pk=pk, user=request.user)

    try:
        body = json.loads(request.body) if request.body else {}
    except Exception:
        body = {}
    summary_only = body.get('summary_only', False)

    exp_lines = []
    for exp in (resume.work_experience_json or [])[:4]:
        exp_lines.append(f"- {exp.get('title','')} at {exp.get('company','')}")
        for b in exp.get('bullets', [])[:3]:
            exp_lines.append(f"  • {b}")

    resume_ctx = (
        f"Name: {resume.full_name or ''}\n"
        f"Current summary: {resume.professional_summary or '(none yet)'}\n"
        f"Skills: {resume.skills_raw or ''}\n"
        f"Experience:\n" + '\n'.join(exp_lines)
    ).strip()

    try:
        if summary_only:
            new_summary = chat(
                system_prompt=(
                    'You are an expert resume writer. Write a compelling 2-3 sentence '
                    'professional summary for the candidate based on their background. '
                    'Be specific, use strong action words, mention key strengths. '
                    'Return ONLY the summary text, nothing else.'
                ),
                user_prompt=resume_ctx,
                temperature=0.7,
            )
            resume.professional_summary = new_summary
            resume.save(update_fields=['professional_summary'])
            return JsonResponse({'success': True, 'summary': new_summary})

        else:
            result = chat_json(
                system_prompt=(
                    'You are an expert resume writer. Improve this resume and return '
                    'ONLY valid JSON with this exact shape — no markdown:\n'
                    '{"summary": "<improved 2-3 sentence summary>", '
                    '"skills_raw": "<comma-separated improved skills>"}'
                ),
                user_prompt=f'Resume:\n{resume_ctx}',
                temperature=0.6,
            )
            resume.professional_summary = result.get('summary', resume.professional_summary)
            resume.skills_raw           = result.get('skills_raw', resume.skills_raw)
            resume.work_experience_json = result.get('work_experience_json', resume.work_experience_json)
            resume.ai_optimized         = True
            resume.ai_optimized_at      = datetime.now()
            resume.save()
            return JsonResponse({
                'success': True,
                'summary': resume.professional_summary,
                'skills':  resume.skills_raw,
            })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ─────────────────────────────────────────────────────────────────────────────
# Auto ATS Score  ── now uses Groq
# ─────────────────────────────────────────────────────────────────────────────
@login_required
@require_http_methods(["POST"])
def auto_ats_score(request, pk):
    from .groq_client import chat_json
    resume = get_object_or_404(Resume, pk=pk, user=request.user)

    lines = [resume.professional_summary or '', resume.skills_raw or '']
    for exp in (resume.work_experience_json or []):
        lines += [exp.get('title', ''), exp.get('company', '')]
        lines += exp.get('bullets', [])
    for edu in (resume.education_json or []):
        lines.append(edu.get('degree', ''))

    resume_text = '\n'.join(filter(None, lines))
    if not resume_text.strip():
        return JsonResponse({'score': 0, 'feedback': [], 'strengths': []})

    try:
        data = chat_json(
            system_prompt=(
                'You are an ATS expert. Analyse the resume and return ONLY valid JSON:\n'
                '{"score":<0-100 integer>,'
                '"feedback":[<5 short actionable improvement strings>],'
                '"strengths":[<3 short strength strings>]}'
            ),
            user_prompt=f'Resume:\n{resume_text[:3000]}',
            temperature=0.2,
        )
        resume.ats_score = int(data.get('score', 0))
        resume.save(update_fields=['ats_score'])
        return JsonResponse({
            'score':     resume.ats_score,
            'feedback':  data.get('feedback', []),
            'strengths': data.get('strengths', []),
        })
    except Exception as e:
        return JsonResponse({'score': resume.ats_score or 0, 'error': str(e)}, status=500)


# ─────────────────────────────────────────────────────────────────────────────
# Cover Letter Generator  ── now uses Groq
# ─────────────────────────────────────────────────────────────────────────────
@login_required
@require_http_methods(["POST"])
def generate_cover_letter(request, pk):
    from .groq_client import chat
    resume = get_object_or_404(Resume, pk=pk, user=request.user)

    try:
        body         = json.loads(request.body)
        job_title    = body.get('job_title', '').strip()
        company_name = body.get('company_name', '').strip()
        job_desc     = body.get('job_description', '').strip()
        tone         = body.get('tone', 'professional')

        if not job_title or not company_name:
            return JsonResponse({'error': 'Job title and company name are required.'}, status=400)

        exp_lines = []
        for exp in (resume.work_experience_json or [])[:3]:
            exp_lines.append(f"- {exp.get('title')} at {exp.get('company')}")
            for b in exp.get('bullets', [])[:2]:
                exp_lines.append(f"  • {b}")

        resume_ctx = (
            f"Name: {resume.full_name}\n"
            f"Summary: {resume.professional_summary or ''}\n"
            f"Skills: {resume.skills_raw or ''}\n"
            f"Experience:\n" + '\n'.join(exp_lines)
        ).strip()

        jd_section = f"\n\nJob Description:\n{job_desc[:1500]}" if job_desc else ""

        letter = chat(
            system_prompt=(
                f'You are an expert career coach writing a {tone} cover letter. '
                'Write exactly 3 paragraphs: strong opening, achievement-focused body, '
                'confident closing. Use specific numbers from the resume. '
                'No subject line. No "Dear Hiring Manager" header. Just the 3 paragraphs.'
            ),
            user_prompt=(
                f"Write a cover letter for {resume.full_name} "
                f"applying to {job_title} at {company_name}.\n\n"
                f"Resume:\n{resume_ctx}{jd_section}"
            ),
            temperature=0.7,
        )
        return JsonResponse({'cover_letter': letter, 'success': True})

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid request body.'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# ─────────────────────────────────────────────────────────────────────────────
# JD Matcher  ── now uses Groq
# ─────────────────────────────────────────────────────────────────────────────
@login_required
@require_http_methods(["POST"])
def jd_match(request, pk):
    from .groq_client import chat_json
    resume = get_object_or_404(Resume, pk=pk, user=request.user)

    try:
        body    = json.loads(request.body)
        jd_text = body.get('job_description', '').strip()

        if len(jd_text) < 50:
            return JsonResponse(
                {'error': 'Please paste a full job description (at least 50 characters).'},
                status=400
            )

        bullets = []
        for exp in (resume.work_experience_json or [])[:4]:
            bullets.extend(exp.get('bullets', []))

        resume_text = (
            f"Summary: {resume.professional_summary or ''}\n"
            f"Skills: {resume.skills_raw or ''}\n"
            f"Bullets: {' | '.join(bullets[:10])}"
        ).strip()

        data = chat_json(
            system_prompt=(
                'You are an ATS and resume expert. '
                'Return ONLY valid JSON — no markdown, no extra text:\n'
                '{\n'
                '  "match_percent": <0-100 integer>,\n'
                '  "matched_keywords": [<up to 10 keyword strings>],\n'
                '  "missing_keywords": [<up to 10 keyword strings>],\n'
                '  "rewritten_bullets": [<3 improved bullet strings using missing keywords>],\n'
                '  "summary": "<2 sentence plain English summary of the match>"\n'
                '}'
            ),
            user_prompt=f"Resume:\n{resume_text}\n\nJob Description:\n{jd_text[:2500]}",
            temperature=0.2,
        )
        return JsonResponse({
            'success':           True,
            'match_percent':     data.get('match_percent', 0),
            'matched_keywords':  data.get('matched_keywords', []),
            'missing_keywords':  data.get('missing_keywords', []),
            'rewritten_bullets': data.get('rewritten_bullets', []),
            'summary':           data.get('summary', ''),
        })

    except json.JSONDecodeError as e:
        return JsonResponse({'error': f'Could not parse AI response: {e}'}, status=500)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# ─────────────────────────────────────────────────────────────────────────────
# Public Resume Sharing
# ─────────────────────────────────────────────────────────────────────────────
def public_resume(request, token):
    resume  = get_object_or_404(Resume, share_token=token, is_public=True)
    partial = _PARTIAL.get(resume.template, 'resumes/partials/classic_professional.html')
    return render(request, 'resumes/public_resume.html', {'resume': resume, 'partial': partial})


@login_required
@require_http_methods(["POST"])
def toggle_share(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    if not resume.is_public:
        if not resume.share_token:
            resume.share_token = uuid.uuid4()
        resume.is_public = True
        resume.save(update_fields=['is_public', 'share_token'])
        share_url = request.build_absolute_uri(f'/r/{resume.share_token}/')
        return JsonResponse({'enabled': True, 'url': share_url})
    else:
        resume.is_public = False
        resume.save(update_fields=['is_public'])
        return JsonResponse({'enabled': False, 'url': ''})


# ─────────────────────────────────────────────────────────────────────────────
# Interview Prep  ── now uses Groq
# ─────────────────────────────────────────────────────────────────────────────
@login_required
@require_http_methods(["POST"])
def interview_prep(request, pk):
    from .groq_client import chat_json
    resume = get_object_or_404(Resume, pk=pk, user=request.user)

    try:
        body           = json.loads(request.body)
        job_title      = body.get('job_title', '').strip()
        company_name   = body.get('company_name', '').strip()
        interview_type = body.get('interview_type', 'general')

        if not job_title:
            return JsonResponse({'error': 'Job title is required.'}, status=400)

        exp_lines = []
        for exp in (resume.work_experience_json or [])[:3]:
            exp_lines.append(f"{exp.get('title','')} at {exp.get('company','')}")
            for b in exp.get('bullets', [])[:2]:
                exp_lines.append(f"  • {b}")

        resume_ctx = (
            f"Candidate: {resume.full_name}\n"
            f"Summary: {resume.professional_summary or ''}\n"
            f"Skills: {resume.skills_raw or ''}\n"
            f"Experience:\n" + '\n'.join(exp_lines)
        ).strip()

        type_guide = {
            'general':    'Mix of background, motivation, and situational questions.',
            'technical':  'Focus on technical depth, system design, and problem solving.',
            'behavioral': 'STAR-method questions about real past experiences.',
        }.get(interview_type, 'Mix of question types.')

        questions = chat_json(
            system_prompt=(
                f'You are a senior interviewer at {company_name or "a top company"}. '
                f'Generate exactly 10 interview questions for a {job_title} role. '
                f'{type_guide} '
                'Each question must have a strong model answer tailored to this candidate. '
                'Return ONLY a JSON array — no markdown:\n'
                '[{"question":"...","category":"Technical|Behavioral|Situational|Background",'
                '"model_answer":"...","tip":"<one short interview tip>"}]'
            ),
            user_prompt=f'Resume:\n{resume_ctx}',
            temperature=0.7,
        )

        if resume.user.email:
            _send_interview_email(
                resume.user.email, resume.full_name or 'there',
                job_title, company_name, questions
            )

        return JsonResponse({'success': True, 'questions': questions})

    except json.JSONDecodeError as e:
        return JsonResponse({'error': f'AI parse error: {e}'}, status=500)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def _send_interview_email(to_email, name, job_title, company, questions):
    from django.core.mail import send_mail
    from django.conf import settings
    lines = [
        f"Hi {name},\n",
        f"Here are your AI-generated interview questions for {job_title}"
        + (f" at {company}" if company else "") + ":\n",
    ]
    for i, q in enumerate(questions[:10], 1):
        lines += [
            f"\n{'─'*60}",
            f"Q{i}: {q.get('question','')}",
            f"Category: {q.get('category','')}",
            f"Model Answer: {q.get('model_answer','')}",
            f"💡 Tip: {q.get('tip','')}",
        ]
    lines.append("\n\nGood luck! 🎯\n— CareerForge AI")
    try:
        send_mail(
            subject=f"🎯 Interview Prep: {job_title}" + (f" at {company}" if company else ""),
            message='\n'.join(lines),
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@careerforge.ai'),
            recipient_list=[to_email],
            fail_silently=True,
        )
    except Exception:
        pass


# ─────────────────────────────────────────────────────────────────────────────
# LinkedIn Import  ── now uses Groq
# ─────────────────────────────────────────────────────────────────────────────
@login_required
@require_http_methods(["POST"])
def linkedin_import(request, pk):
    from .groq_client import chat_json
    resume = get_object_or_404(Resume, pk=pk, user=request.user)

    try:
        body          = json.loads(request.body)
        linkedin_text = body.get('linkedin_text', '').strip()

        if len(linkedin_text) < 50:
            return JsonResponse({'error': 'Please paste more of your LinkedIn profile.'}, status=400)

        data = chat_json(
            system_prompt=(
                'You are an expert resume parser. Extract ALL structured data from the LinkedIn profile text provided. '
                'Return ONLY valid JSON with no markdown, no code fences, no extra text. '
                'Extract every section you can find. Use empty arrays [] for missing sections, empty string "" for missing fields.\n\n'
                'JSON schema:\n'
                '{\n'
                '  "full_name": "",\n'
                '  "job_title": "",\n'
                '  "email": "",\n'
                '  "phone": "",\n'
                '  "location": "",\n'
                '  "linkedin_url": "",\n'
                '  "github_url": "",\n'
                '  "portfolio_url": "",\n'
                '  "professional_summary": "<craft a compelling 2-3 sentence professional summary from their experience>",\n'
                '  "skills_raw": "<all skills comma-separated>",\n'
                '  "work_experience_json": [\n'
                '    {\n'
                '      "title": "",\n'
                '      "company": "",\n'
                '      "location": "",\n'
                '      "start_date": "",\n'
                '      "end_date": "",\n'
                '      "is_current": false,\n'
                '      "bullets": ["achievement or responsibility 1", "achievement 2"]\n'
                '    }\n'
                '  ],\n'
                '  "education_json": [\n'
                '    {\n'
                '      "degree": "",\n'
                '      "field_of_study": "",\n'
                '      "institution": "",\n'
                '      "start_date": "",\n'
                '      "end_date": "",\n'
                '      "gpa": ""\n'
                '    }\n'
                '  ],\n'
                '  "projects_json": [\n'
                '    {\n'
                '      "name": "",\n'
                '      "description": "",\n'
                '      "technologies": "",\n'
                '      "url": ""\n'
                '    }\n'
                '  ],\n'
                '  "certifications_json": [\n'
                '    {\n'
                '      "name": "",\n'
                '      "issuer": "",\n'
                '      "date": "",\n'
                '      "expiry": ""\n'
                '    }\n'
                '  ],\n'
                '  "languages_json": [\n'
                '    {\n'
                '      "language": "",\n'
                '      "proficiency": ""\n'
                '    }\n'
                '  ]\n'
                '}'
            ),
            user_prompt=f'Parse this LinkedIn profile / resume text and extract ALL sections:\n\n{linkedin_text[:6000]}',
            temperature=0.1,
        )
        return JsonResponse({'success': True, 'data': data})

    except json.JSONDecodeError as e:
        return JsonResponse({'error': f'Could not parse profile: {e}'}, status=500)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_http_methods(['POST'])
def paste_text_import(request, pk):
    """Parse any pasted resume text (not just LinkedIn) into all resume fields."""
    from .groq_client import chat_json
    resume = get_object_or_404(Resume, pk=pk, user=request.user)

    try:
        body       = json.loads(request.body)
        paste_text = body.get('paste_text', '').strip()

        if len(paste_text) < 50:
            return JsonResponse({'error': 'Please paste more text (at least a few lines).'}, status=400)

        data = chat_json(
            system_prompt=(
                'You are an expert resume parser. The user has pasted raw resume or CV text. '
                'Extract ALL structured data you can find. '
                'Return ONLY valid JSON with no markdown, no code fences. '
                'Use empty arrays [] for missing sections, empty string "" for missing fields. '
                'For bullets in experience, write them as strong achievement-oriented statements. '
                'If a summary is not found, craft one from the experience.\n\n'
                'JSON schema:\n'
                '{\n'
                '  "full_name": "",\n'
                '  "job_title": "",\n'
                '  "email": "",\n'
                '  "phone": "",\n'
                '  "location": "",\n'
                '  "linkedin_url": "",\n'
                '  "github_url": "",\n'
                '  "portfolio_url": "",\n'
                '  "professional_summary": "",\n'
                '  "skills_raw": "<all skills comma-separated>",\n'
                '  "work_experience_json": [\n'
                '    {"title":"","company":"","location":"","start_date":"","end_date":"","is_current":false,"bullets":[]}\n'
                '  ],\n'
                '  "education_json": [\n'
                '    {"degree":"","field_of_study":"","institution":"","start_date":"","end_date":"","gpa":""}\n'
                '  ],\n'
                '  "projects_json": [\n'
                '    {"name":"","description":"","technologies":"","url":""}\n'
                '  ],\n'
                '  "certifications_json": [\n'
                '    {"name":"","issuer":"","date":"","expiry":""}\n'
                '  ],\n'
                '  "languages_json": [\n'
                '    {"language":"","proficiency":""}\n'
                '  ]\n'
                '}'
            ),
            user_prompt=f'Parse this resume text and extract ALL sections:\n\n{paste_text[:6000]}',
            temperature=0.1,
        )
        return JsonResponse({'success': True, 'data': data})

    except json.JSONDecodeError as e:
        return JsonResponse({'error': f'Could not parse: {e}'}, status=500)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# ─────────────────────────────────────────────────────────────────────────────
# Admin Dashboard
# ─────────────────────────────────────────────────────────────────────────────
@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        from django.http import Http404
        raise Http404

    from django.contrib.auth import get_user_model
    from django.db.models import Count
    from django.utils import timezone
    from datetime import timedelta
    User = get_user_model()

    now       = timezone.now()
    week_ago  = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)
    resumes   = Resume.objects.all()

    template_counts = list(
        resumes.values('template').annotate(count=Count('id')).order_by('-count')[:8]
    )
    daily_signups = []
    for i in range(6, -1, -1):
        day = now - timedelta(days=i)
        daily_signups.append({
            'day':   day.strftime('%a'),
            'count': User.objects.filter(date_joined__date=day.date()).count(),
        })

    stats = {
        'total_users':      User.objects.count(),
        'new_users_week':   User.objects.filter(date_joined__gte=week_ago).count(),
        'new_users_month':  User.objects.filter(date_joined__gte=month_ago).count(),
        'total_resumes':    resumes.count(),
        'new_resumes_week': resumes.filter(created_at__gte=week_ago).count(),
        'ai_optimized':     resumes.filter(ai_optimized=True).count(),
        'public_resumes':   resumes.filter(is_public=True).count(),
        'avg_ats_score':    int(resumes.aggregate(avg=Avg('ats_score'))['avg'] or 0),
        'ats_reports':      ATSReport.objects.count(),
    }

    return render(request, 'admin/careerforge_dashboard.html', {
        'stats':           stats,
        'template_counts': template_counts,
        'daily_signups':   daily_signups,
        'recent_users':    User.objects.order_by('-date_joined')[:10],
        'recent_resumes':  resumes.select_related('user').order_by('-created_at')[:10],
    })


# ─────────────────────────────────────────────────────────────────────────────
# Welcome Email
# ─────────────────────────────────────────────────────────────────────────────
def send_welcome_email(user):
    from django.core.mail import send_mail
    from django.conf import settings
    site = getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000')
    try:
        send_mail(
            subject='🚀 Welcome to CareerForge AI!',
            message=f"""Hi {user.first_name or user.username},

Welcome to CareerForge AI — your AI-powered resume builder!

Here's what you can do right now:
✅  Build a stunning resume with 13 professional templates
🤖  AI-optimize your content with one click
📊  Get your ATS score and beat applicant tracking systems
🎯  Match your resume to any job description
✉️   Generate tailored cover letters in seconds
🎤  Prepare for interviews with AI-generated questions
🔗  Share your resume with a public link

Get started: {site}/dashboard/resumes/new/

Good luck with your job search!
— The CareerForge Team
""",
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@careerforge.ai'),
            recipient_list=[user.email],
            fail_silently=True,
        )
    except Exception:
        pass