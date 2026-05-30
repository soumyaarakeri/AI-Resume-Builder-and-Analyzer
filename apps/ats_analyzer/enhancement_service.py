"""
ATS Enhancement Service — CareerForge AI
Generates:
1. Detailed AI resume fix suggestions (section-by-section)
2. YouTube video recommendations based on missing skills
"""
import json
import re
from urllib.parse import quote_plus
from django.conf import settings

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


# ── YouTube resource templates ────────────────────────────────────────────
# Curated by skill/domain — real, evergreen videos
YOUTUBE_RESOURCES = {
    # Resume writing fundamentals
    'resume':       {'title': 'How to Write a Resume (2024) – Step by Step', 'channel': 'Jeff Su', 'query': 'how to write ATS resume 2024'},
    'ats':          {'title': 'Beat the ATS System – Resume Tips', 'channel': 'Self Made Millennial', 'query': 'beat ATS resume system tips'},
    'summary':      {'title': 'Resume Summary Statement – How to Write It', 'channel': 'Linda Raynier', 'query': 'resume professional summary how to write'},
    'keywords':     {'title': 'How to Add Keywords to Your Resume', 'channel': 'Andrew LaCivita', 'query': 'resume keywords ATS optimization'},
    'bullets':      {'title': 'Resume Bullet Points – STAR Method Explained', 'channel': 'Jeff Su', 'query': 'resume bullet points STAR method achievement'},
    'quantify':     {'title': 'Quantify Your Resume Achievements', 'channel': 'Resume Worded', 'query': 'quantify resume achievements numbers metrics'},
    'cover_letter': {'title': 'Cover Letter That Gets You Hired', 'channel': 'Jeff Su', 'query': 'cover letter writing tips 2024'},

    # Technical skills
    'python':       {'title': 'Python Full Course for Beginners', 'channel': 'Programming with Mosh', 'query': 'python tutorial full course beginners'},
    'sql':          {'title': 'SQL Tutorial – Full Database Course', 'channel': 'freeCodeCamp', 'query': 'SQL tutorial full course freeCodeCamp'},
    'javascript':   {'title': 'JavaScript Full Course for Beginners', 'channel': 'Dave Gray', 'query': 'javascript full course beginners 2024'},
    'react':        {'title': 'React JS Full Course', 'channel': 'Dave Gray', 'query': 'react js full course tutorial 2024'},
    'docker':       {'title': 'Docker Tutorial for Beginners', 'channel': 'TechWorld with Nana', 'query': 'docker tutorial beginners techworld nana'},
    'kubernetes':   {'title': 'Kubernetes Tutorial for Beginners', 'channel': 'TechWorld with Nana', 'query': 'kubernetes tutorial beginners full course'},
    'aws':          {'title': 'AWS Certified Cloud Practitioner Course', 'channel': 'freeCodeCamp', 'query': 'AWS cloud practitioner certification course'},
    'machine learning': {'title': 'Machine Learning Full Course', 'channel': 'Simplilearn', 'query': 'machine learning full course beginners'},
    'data science': {'title': 'Data Science Full Course 2024', 'channel': 'Ken Jee', 'query': 'data science full course roadmap 2024'},
    'excel':        {'title': 'Excel Tutorial for Beginners', 'channel': 'Kevin Stratvert', 'query': 'excel tutorial beginners full course'},
    'tableau':      {'title': 'Tableau Tutorial for Beginners', 'channel': 'Simplilearn', 'query': 'tableau tutorial beginners full course'},
    'git':          {'title': 'Git and GitHub for Beginners', 'channel': 'freeCodeCamp', 'query': 'git github beginners crash course'},
    'agile':        {'title': 'Agile Project Management Full Course', 'channel': 'Simplilearn', 'query': 'agile scrum project management tutorial'},

    # Soft skills
    'communication': {'title': 'Professional Communication Skills', 'channel': 'Practical Psychology', 'query': 'professional communication skills workplace'},
    'leadership':    {'title': 'Leadership Skills – How to Lead Effectively', 'channel': 'Simon Sinek', 'query': 'leadership skills how to lead team effectively'},
    'interview':     {'title': 'Job Interview Tips – How to Answer Any Question', 'channel': 'Jeff Su', 'query': 'job interview tips how to answer questions 2024'},
    'linkedin':      {'title': 'LinkedIn Profile Optimization Tips', 'channel': 'Joshua Fluke', 'query': 'linkedin profile optimization tips get hired'},
    'networking':    {'title': 'Professional Networking – How to Build Connections', 'channel': 'Andrew LaCivita', 'query': 'professional networking tips career growth'},

    # Finance / Business
    'finance':       {'title': 'Financial Analysis Fundamentals', 'channel': 'The Plain Bagel', 'query': 'financial analysis fundamentals beginners'},
    'excel finance': {'title': 'Excel for Finance – Financial Modeling', 'channel': 'Kenji Explains', 'query': 'excel financial modeling tutorial'},
    'mba':           {'title': 'MBA Skills – Strategy & Business Fundamentals', 'channel': 'HBR', 'query': 'business strategy mba skills fundamentals'},
}

SECTION_LABELS = {
    'Professional Summary': 'summary',
    'Work Experience':      'bullets',
    'Skills Section':       'keywords',
    'Education':            'resume',
    'Contact Information':  'resume',
}


def _make_youtube_url(query):
    return f"https://www.youtube.com/results?search_query={quote_plus(query)}"


def _get_youtube_resources(missing_keywords, missing_sections, job_title, overall_score):
    """Build a curated list of YouTube resources based on analysis gaps."""
    resources = []
    seen_queries = set()

    def add_resource(key, reason):
        if key in YOUTUBE_RESOURCES and key not in seen_queries:
            seen_queries.add(key)
            r = YOUTUBE_RESOURCES[key]
            resources.append({
                'title':     r['title'],
                'channel':   r['channel'],
                'url':       _make_youtube_url(r['query']),
                'reason':    reason,
                'thumbnail': f"https://img.youtube.com/vi/search/0.jpg",
                'query':     r['query'],
            })

    # Always add ATS basics if score is low
    if overall_score < 70:
        add_resource('ats', 'Your overall ATS score needs improvement — learn how ATS systems work')
        add_resource('keywords', 'Missing keywords are hurting your score significantly')

    # Add based on missing sections
    for section in missing_sections:
        key = SECTION_LABELS.get(section)
        if key:
            add_resource(key, f'Your resume is missing a {section} section')

    # Add quantification if content score is low
    add_resource('quantify', 'Add numbers and metrics to make your bullets stronger')
    add_resource('bullets', 'Improve your bullet points with action verbs and achievements')

    # Add based on missing technical keywords
    for kw in missing_keywords[:10]:
        kw_lower = kw.lower()
        for skill_key in YOUTUBE_RESOURCES:
            if skill_key in kw_lower or kw_lower in skill_key:
                add_resource(skill_key, f'Learn {kw} to fill this skill gap on your resume')
                break

    # Add job-title specific
    if job_title:
        jt = job_title.lower()
        if any(w in jt for w in ['data', 'analyst', 'scientist']):
            add_resource('data science', f'Strengthen your data skills for the {job_title} role')
            add_resource('sql', 'SQL is essential for most data roles')
        elif any(w in jt for w in ['developer', 'engineer', 'programmer']):
            add_resource('git', 'Version control is expected in all software engineering roles')
        elif any(w in jt for w in ['finance', 'accounting', 'banking']):
            add_resource('excel finance', 'Excel financial modeling is key for finance roles')
        elif any(w in jt for w in ['manager', 'lead', 'director']):
            add_resource('leadership', f'Leadership skills are critical for {job_title} positions')

    # Always add interview prep
    add_resource('interview', 'Prepare for interviews once your resume gets you shortlisted')
    add_resource('linkedin', 'Optimize your LinkedIn to complement your improved resume')

    return resources[:8]  # max 8 videos


def _generate_ai_fixes_mock(report):
    """Fallback mock AI fixes when OpenAI is not available."""
    fixes = []

    if report.missing_sections:
        for section in report.missing_sections:
            fixes.append({
                'section': section,
                'priority': 'HIGH',
                'issue': f'Your resume is missing a {section} section',
                'fix': f'Add a clearly labeled {section} section',
                'example': _get_section_example(section),
                'impact': '+10-15 ATS points',
            })

    if report.missing_keywords:
        top_missing = report.missing_keywords[:6]
        fixes.append({
            'section': 'Skills & Keywords',
            'priority': 'HIGH',
            'issue': f'Missing {len(report.missing_keywords)} important keywords from the job description',
            'fix': f'Add these keywords naturally throughout your resume: {", ".join(top_missing)}',
            'example': f'In your Skills section: "{", ".join(top_missing[:4])}"\nIn your experience bullets: "Utilized {top_missing[0]} to improve team efficiency by 25%"',
            'impact': f'+{min(25, len(report.missing_keywords) * 2)} ATS points',
        })

    if report.content_score < 60:
        fixes.append({
            'section': 'Work Experience Bullets',
            'priority': 'HIGH',
            'issue': 'Your experience bullets lack quantified achievements and strong action verbs',
            'fix': 'Rewrite each bullet using the formula: [Action Verb] + [What you did] + [Result with number]',
            'example': (
                'BEFORE: "Responsible for managing social media accounts"\n'
                'AFTER:  "Grew Instagram following by 340% (12K→54K) in 6 months through data-driven content strategy"'
            ),
            'impact': '+15-20 ATS content score points',
        })

    if report.keyword_score < 60:
        fixes.append({
            'section': 'Professional Summary',
            'priority': 'MEDIUM',
            'issue': 'Your summary does not reflect the job description language',
            'fix': 'Rewrite your summary to mirror exact phrases from the job posting',
            'example': (
                f'Include phrases like: "{report.missing_keywords[0] if report.missing_keywords else "relevant skill"}" '
                f'and "{report.missing_keywords[1] if len(report.missing_keywords) > 1 else "key requirement"}" '
                'within your first 3 sentences.'
            ),
            'impact': '+8-12 keyword score points',
        })

    fixes.append({
        'section': 'Resume Format',
        'priority': 'LOW',
        'issue': 'Formatting issues may cause ATS parsing failures',
        'fix': 'Use standard section headers (Experience, Education, Skills), avoid tables/columns, use plain fonts',
        'example': 'Use headers exactly as: "WORK EXPERIENCE", "EDUCATION", "SKILLS" — ATS systems look for these exact labels',
        'impact': '+5-10 format score points',
    })

    return fixes


def _get_section_example(section):
    examples = {
        'Professional Summary': (
            'Results-driven Software Engineer with 4+ years building scalable web applications. '
            'Expert in Python, React, and AWS with a track record of reducing system latency by 40%. '
            'Passionate about clean code and agile development practices.'
        ),
        'Skills Section': (
            'Technical Skills: Python, JavaScript, React, Node.js, PostgreSQL, Docker, AWS, Git\n'
            'Soft Skills: Team Leadership, Agile/Scrum, Cross-functional Collaboration, Problem Solving'
        ),
        'Work Experience': (
            'Software Engineer | ABC Company | Jan 2022 – Present\n'
            '• Led migration of monolithic app to microservices, reducing deployment time by 60%\n'
            '• Built REST APIs serving 500K+ daily requests with 99.9% uptime\n'
            '• Mentored 3 junior developers, improving team velocity by 25%'
        ),
        'Education': (
            'B.S. Computer Science | University of Technology | 2018–2022\n'
            'GPA: 3.7/4.0 | Dean\'s List | Relevant Coursework: Data Structures, Algorithms, ML'
        ),
        'Contact Information': (
            'John Doe | john.doe@email.com | +1 (555) 123-4567\n'
            'LinkedIn: linkedin.com/in/johndoe | GitHub: github.com/johndoe | New York, NY'
        ),
    }
    return examples.get(section, f'Add a well-structured {section} with relevant details.')


def _generate_ai_fixes_openai(report):
    """Generate detailed fixes using OpenAI."""
    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        prompt = f"""You are an expert resume coach and ATS specialist. Analyze this resume assessment and provide detailed, actionable fixes.

ATS Score: {report.overall_score}/100
Job Title: {report.job_title or 'Not specified'}
Missing Keywords: {', '.join(report.missing_keywords[:15])}
Missing Sections: {', '.join(report.missing_sections)}
Keyword Score: {report.keyword_score}/100
Content Score: {report.content_score}/100
Format Score: {report.format_score}/100

Resume Text (first 1500 chars):
{report.resume_text[:1500]}

Job Description (first 800 chars):
{report.job_description[:800]}

Provide EXACTLY 5 specific, actionable resume fixes. Return ONLY a JSON array like this:
[
  {{
    "section": "Section name",
    "priority": "HIGH/MEDIUM/LOW",
    "issue": "Specific problem found",
    "fix": "Exactly what to do to fix it",
    "example": "Before and after example",
    "impact": "Expected score improvement"
  }}
]
No markdown, no explanation — pure JSON array only."""

        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500,
            temperature=0.6,
        )
        text = response.choices[0].message.content.strip()
        text = re.sub(r'```(?:json)?', '', text).strip().rstrip('`')
        return json.loads(text)
    except Exception as e:
        print(f"[ATS Enhancement] OpenAI error: {e}")
        return None


def _generate_rewritten_summary_openai(report):
    """Generate an AI-rewritten professional summary."""
    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        prompt = f"""Rewrite this professional summary to score higher on ATS for the target job.

Target Job: {report.job_title or 'the target role'}
Missing Keywords to include: {', '.join(report.missing_keywords[:8])}
Current Summary: {report.resume_text[:500]}
Job Description: {report.job_description[:600]}

Write ONLY the new professional summary (3-4 sentences, ~80 words). No labels, no quotes."""

        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return ""


def generate_enhancements(report):
    """
    Main entry point. Generates AI fixes + YouTube resources for an ATS report.
    Returns an ATSEnhancement instance.
    """
    from .models import ATSEnhancement

    # Try OpenAI first, fall back to mock
    ai_fixes = None
    rewritten_summary = ""
    if OPENAI_AVAILABLE and getattr(settings, 'OPENAI_API_KEY', ''):
        ai_fixes = _generate_ai_fixes_openai(report)
        rewritten_summary = _generate_rewritten_summary_openai(report)

    if not ai_fixes:
        ai_fixes = _generate_ai_fixes_mock(report)

    # Keyword usage tips
    kw_tips = []
    for kw in report.missing_keywords[:8]:
        kw_tips.append({
            'keyword': kw,
            'where':   _suggest_keyword_placement(kw),
            'example': f'Utilized {kw} to deliver measurable business outcomes',
        })

    # YouTube resources
    yt_resources = _get_youtube_resources(
        report.missing_keywords,
        report.missing_sections,
        report.job_title,
        report.overall_score,
    )

    # Save or update enhancement
    enhancement, _ = ATSEnhancement.objects.update_or_create(
        report=report,
        defaults={
            'ai_resume_fixes':         ai_fixes,
            'ai_rewritten_summary':    rewritten_summary,
            'ai_missing_keywords_usage': kw_tips,
            'youtube_resources':       yt_resources,
        }
    )
    return enhancement


def _suggest_keyword_placement(keyword):
    kw = keyword.lower()
    if any(w in kw for w in ['python','java','sql','react','aws','docker','git','excel','tableau']):
        return 'Skills section + Experience bullets'
    elif any(w in kw for w in ['led','managed','delivered','built','created']):
        return 'Work experience bullet points'
    elif any(w in kw for w in ['degree','certification','mba','phd']):
        return 'Education section'
    else:
        return 'Professional summary + Skills section'
