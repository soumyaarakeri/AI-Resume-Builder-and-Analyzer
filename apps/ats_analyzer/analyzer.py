"""
ATS Analyzer Engine — CareerForge AI
Performs comprehensive ATS scoring: keyword match, section detection,
content quality, format check. No ML deps — pure Python.
"""
import re
import io
from collections import Counter
from typing import Dict, Any, List

# ── Section keyword patterns ──────────────────────────────────────────────
SECTION_PATTERNS = {
    'summary':       r'\b(summary|objective|profile|about me|overview|introduction)\b',
    'experience':    r'\b(experience|employment|work history|positions held|career|professional background)\b',
    'education':     r'\b(education|academic|degree|university|college|school|qualification)\b',
    'skills':        r'\b(skills|technologies|competencies|expertise|technical skills|proficiencies|tools)\b',
    'projects':      r'\b(projects|portfolio|key projects|personal projects|github)\b',
    'certifications':r'\b(certification|certificate|license|credential|award|honour|honor)\b',
    'contact':       r'\b([a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}|\+?[\d\s\-\(\)]{7,}|linkedin\.com|github\.com)\b',
}

ACTION_VERBS = {
    'achieved','accelerated','administered','advised','analyzed','architected',
    'automated','built','championed','collaborated','coordinated','created',
    'defined','delivered','deployed','designed','developed','directed',
    'drove','eliminated','established','exceeded','executed','facilitated',
    'generated','grew','implemented','improved','increased','initiated',
    'innovated','integrated','launched','led','managed','mentored',
    'migrated','modernized','negotiated','optimized','orchestrated',
    'oversaw','partnered','pioneered','produced','reduced','resolved',
    'scaled','secured','shipped','simplified','spearheaded','streamlined',
    'transformed','utilized',
}

STOP_WORDS = {
    'a','an','the','and','or','but','in','on','at','to','for','of','with',
    'by','from','is','are','was','were','be','been','have','has','had',
    'do','does','did','will','would','could','should','may','might','shall',
    'that','this','these','those','it','its','we','our','you','your','they',
    'their','he','she','his','her','i','me','my','us',
    'as','if','so','yet','nor','also','both','not','no','more','most',
    'any','all','each','every','about','above','after','before','between',
    'other','such','than','then','there','through','under','up','using',
    'when','where','while','who','whom','which','what','how','very',
    'can','cannot','just','like','even','much','many','some','same',
    'new','good','great','strong','able','must','need','require',
}


# ── Text extraction ───────────────────────────────────────────────────────

def extract_text_from_pdf(file_obj) -> str:
    try:
        import pdfplumber
        parts = []
        with pdfplumber.open(file_obj) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    parts.append(text)
        return '\n'.join(parts)
    except ImportError:
        return _pdf_fallback(file_obj)
    except Exception as e:
        print(f"[ATS] PDF extraction error: {e}")
        return ""


def _pdf_fallback(file_obj) -> str:
    try:
        from pypdf import PdfReader
        reader = PdfReader(file_obj)
        return '\n'.join(p.extract_text() or '' for p in reader.pages)
    except Exception:
        return ""


def extract_text_from_docx(file_obj) -> str:
    try:
        from docx import Document
        doc = Document(file_obj)
        lines = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        lines.append(cell.text.strip())
        return '\n'.join(lines)
    except Exception as e:
        print(f"[ATS] DOCX extraction error: {e}")
        return ""


# ── Analysis helpers ──────────────────────────────────────────────────────

def extract_keywords(text: str) -> List[str]:
    """Extract significant keywords from text (bigrams + unigrams)."""
    text_lower = text.lower()
    # Common tech / domain multi-word terms first
    phrases = re.findall(r'\b[a-z][a-z0-9+#\-.]{1,}(?:\s[a-z][a-z0-9+#\-.]{1,})?\b', text_lower)
    keywords = []
    for phrase in phrases:
        words = phrase.split()
        # Skip if all stop-words or too short
        if all(w in STOP_WORDS or len(w) < 3 for w in words):
            continue
        keywords.append(phrase)
    # Deduplicate while preserving order (most frequent first)
    freq = Counter(keywords)
    seen = set()
    result = []
    for kw, _ in freq.most_common():
        if kw not in seen:
            seen.add(kw)
            result.append(kw)
    return result[:80]


def detect_sections(text: str) -> Dict[str, bool]:
    t = text.lower()
    return {section: bool(re.search(pattern, t)) for section, pattern in SECTION_PATTERNS.items()}


def check_action_verbs(text: str) -> Dict[str, Any]:
    words = re.findall(r'\b[a-z]+\b', text.lower())
    found = [w for w in words if w in ACTION_VERBS]
    unique_found = list(set(found))
    score = min(100, len(unique_found) * 7)
    return {'count': len(unique_found), 'found': unique_found[:10], 'score': score}


def check_quantified_achievements(text: str) -> Dict[str, Any]:
    percentages = re.findall(r'\d+[\.,]?\d*\s*%', text)
    currency    = re.findall(r'[\$£€]\s*[\d,]+[KMB]?', text, re.IGNORECASE)
    numbers     = re.findall(r'\b\d{2,}[KMB+]?\b', text)
    has_pct     = len(percentages) > 0
    has_cur     = len(currency) > 0
    num_count   = len(percentages) + len(currency) + len(numbers)
    quant_score = min(100, num_count * 14)
    return {
        'number_count':         num_count,
        'has_percentages':      has_pct,
        'has_currency':         has_cur,
        'percentages_found':    percentages[:5],
        'currency_found':       currency[:5],
        'quantification_score': quant_score,
    }


def check_format_issues(text: str) -> List[str]:
    issues = []
    wc = len(text.split())
    if wc < 200:
        issues.append("Resume appears very short — ATS may deprioritise thin content")
    if wc > 900:
        issues.append("Resume is quite long — consider condensing to 1–2 pages")
    if re.search(r'[^\x00-\x7F]{4,}', text):
        issues.append("Non-ASCII / special characters detected — may break ATS parsers")
    if re.search(r'page\s+\d+\s+of\s+\d+', text, re.IGNORECASE):
        issues.append("Page numbers in body text may confuse ATS")
    return issues


# ── Main scoring function ─────────────────────────────────────────────────

def calculate_ats_score(resume_text: str, job_description: str) -> Dict[str, Any]:
    if not resume_text.strip():
        return {'error': 'No resume text could be extracted'}

    rt_lower = resume_text.lower()

    # ── Keyword Analysis (40%) ────────────────────────────────────────────
    jd_keywords = extract_keywords(job_description)
    matched     = [kw for kw in jd_keywords if kw in rt_lower]
    missing_raw = [kw for kw in jd_keywords if kw not in rt_lower and len(kw) > 3]

    # Prioritise missing by JD frequency
    jd_freq = Counter(re.findall(r'\b\w+\b', job_description.lower()))
    missing  = sorted(missing_raw, key=lambda k: sum(jd_freq.get(w,0) for w in k.split()), reverse=True)[:25]

    kw_pct       = (len(matched) / max(len(jd_keywords), 1)) * 100
    keyword_score = min(100, int(kw_pct * 1.25))

    # ── Section Detection (25%) ───────────────────────────────────────────
    sections = detect_sections(resume_text)
    CRITICAL = ['summary','experience','education','skills','contact']
    section_score = int(sum(sections.get(s, False) for s in CRITICAL) / len(CRITICAL) * 100)

    missing_sections = []
    labels = {
        'summary':   'Professional Summary',
        'experience':'Work Experience',
        'education': 'Education',
        'skills':    'Skills Section',
        'contact':   'Contact Information',
    }
    for k in CRITICAL:
        if not sections.get(k):
            missing_sections.append(labels[k])

    # ── Content Quality (25%) ─────────────────────────────────────────────
    qdata  = check_quantified_achievements(resume_text)
    adata  = check_action_verbs(resume_text)
    wc     = len(resume_text.split())
    wc_score = 100 if 250 <= wc <= 750 else max(0, 100 - abs(wc - 500) // 4)
    content_score = min(100, int(
        qdata['quantification_score'] * 0.40 +
        adata['score']                * 0.35 +
        wc_score                      * 0.25
    ))

    # ── Format Score (10%) ────────────────────────────────────────────────
    fmt_issues  = check_format_issues(resume_text)
    format_score = max(30, 100 - len(fmt_issues) * 18)

    # ── Overall ───────────────────────────────────────────────────────────
    overall = int(
        keyword_score  * 0.40 +
        section_score  * 0.25 +
        content_score  * 0.25 +
        format_score   * 0.10
    )

    # ── Suggestions ───────────────────────────────────────────────────────
    suggestions = []
    if kw_pct < 40:
        suggestions.append(f"🎯 Critical: Add these keywords immediately — {', '.join(missing[:6])}")
    elif kw_pct < 65:
        suggestions.append(f"📈 Improve match by including: {', '.join(missing[:4])}")
    if missing_sections:
        suggestions.append(f"📋 Add these missing sections: {', '.join(missing_sections)}")
    if qdata['number_count'] < 3:
        suggestions.append("📊 Add quantified achievements — use numbers, %, $, and scale (e.g. '40% faster', '$2M revenue')")
    if adata['count'] < 5:
        suggestions.append("💪 Start bullet points with strong action verbs: Led, Built, Optimised, Delivered, Reduced, Scaled")
    if wc < 250:
        suggestions.append("📝 Expand experience descriptions — aim for 300–700 words for best ATS performance")
    if fmt_issues:
        suggestions += fmt_issues
    if len(missing) > 6:
        suggestions.append(f"🔑 Also missing domain keywords: {', '.join(missing[6:12])}")

    # ── Strengths ─────────────────────────────────────────────────────────
    strengths = []
    if kw_pct >= 60:
        strengths.append(f"Strong keyword alignment at {kw_pct:.0f}% match")
    if qdata['has_percentages']:
        strengths.append("Percentage-based achievements present")
    if qdata['has_currency']:
        strengths.append("Revenue or financial impact figures included")
    if adata['count'] >= 7:
        strengths.append(f"Excellent use of {adata['count']} unique action verbs")
    if sections.get('summary'):
        strengths.append("Professional summary / objective section found")
    if sections.get('skills'):
        strengths.append("Dedicated skills section detected")
    if sections.get('projects'):
        strengths.append("Projects section adds technical depth")
    if 250 <= wc <= 750:
        strengths.append(f"Optimal length ({wc} words) — ideal for ATS parsing")

    return {
        'overall_score':           overall,
        'keyword_score':           keyword_score,
        'section_score':           section_score,
        'content_score':           content_score,
        'format_score':            format_score,
        'keyword_match_percentage':round(kw_pct, 1),
        'matched_keywords':        matched[:30],
        'missing_keywords':        missing[:20],
        'missing_sections':        missing_sections,
        'improvement_suggestions': suggestions,
        'strengths':               strengths,
        'format_issues':           fmt_issues,
        'word_count':              wc,
        'score_breakdown': {
            'Keywords (40%)':         keyword_score,
            'Sections (25%)':         section_score,
            'Content Quality (25%)':  content_score,
            'Format (10%)':           format_score,
        },
    }
