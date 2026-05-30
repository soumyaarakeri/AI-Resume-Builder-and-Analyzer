"""
Template Registry — CareerForge AI
Defines all available resume templates with domain suggestions and color themes.
"""

# ── Color Themes ─────────────────────────────────────────────────────────────
COLOR_THEMES = {
    'indigo':    {'primary': '#6366f1', 'secondary': '#818cf8', 'dark': '#1e1b4b', 'light': '#eef2ff', 'label': 'Indigo'},
    'violet':    {'primary': '#7c3aed', 'secondary': '#a78bfa', 'dark': '#4c1d95', 'light': '#f5f3ff', 'label': 'Violet'},
    'blue':      {'primary': '#1d4ed8', 'secondary': '#3b82f6', 'dark': '#1e3a5f', 'light': '#eff6ff', 'label': 'Blue'},
    'cyan':      {'primary': '#0891b2', 'secondary': '#22d3ee', 'dark': '#164e63', 'light': '#ecfeff', 'label': 'Cyan'},
    'emerald':   {'primary': '#059669', 'secondary': '#34d399', 'dark': '#064e3b', 'light': '#ecfdf5', 'label': 'Emerald'},
    'teal':      {'primary': '#0d9488', 'secondary': '#2dd4bf', 'dark': '#134e4a', 'light': '#f0fdfa', 'label': 'Teal'},
    'slate':     {'primary': '#334155', 'secondary': '#64748b', 'dark': '#0f172a', 'light': '#f8fafc', 'label': 'Slate'},
    'rose':      {'primary': '#e11d48', 'secondary': '#fb7185', 'dark': '#4c0519', 'light': '#fff1f2', 'label': 'Rose'},
    'amber':     {'primary': '#d97706', 'secondary': '#fbbf24', 'dark': '#451a03', 'light': '#fffbeb', 'label': 'Amber'},
    'orange':    {'primary': '#ea580c', 'secondary': '#fb923c', 'dark': '#431407', 'light': '#fff7ed', 'label': 'Orange'},
    'black':     {'primary': '#111827', 'secondary': '#374151', 'dark': '#030712', 'light': '#f9fafb', 'label': 'Black'},
    'navy':      {'primary': '#1e3a8a', 'secondary': '#2563eb', 'dark': '#172554', 'light': '#eff6ff', 'label': 'Navy'},
}

# ── Template Definitions ──────────────────────────────────────────────────────
TEMPLATES = {
    # ── Tech & Software ──────────────────────────────────────────────────
    'tech_modern': {
        'label':       'Tech Modern',
        'description': 'Clean sidebar layout with skills prominently displayed. Perfect for software engineers.',
        'domains':     ['web_dev', 'devops', 'cybersecurity', 'data_science'],
        'layout':      'sidebar',
        'style':       'modern',
        'default_theme': 'indigo',
        'themes':      ['indigo', 'violet', 'cyan', 'emerald', 'slate', 'blue'],
        'preview_icon': 'fas fa-code',
        'preview_color': '#6366f1',
        'tags':        ['ATS Friendly', 'Skills First', 'GitHub Ready'],
    },
    'tech_minimal': {
        'label':       'Tech Minimal',
        'description': 'Ultra-clean single column. Lets your experience speak. Loved by FAANG recruiters.',
        'domains':     ['web_dev', 'devops', 'data_science'],
        'layout':      'single',
        'style':       'minimal',
        'default_theme': 'slate',
        'themes':      ['slate', 'black', 'navy', 'indigo', 'blue', 'teal'],
        'preview_icon': 'fas fa-terminal',
        'preview_color': '#334155',
        'tags':        ['FAANG Style', 'Clean', 'ATS Optimized'],
    },
    'data_science': {
        'label':       'Data Scientist',
        'description': 'Projects and skills take center stage. Highlights ML models, publications, and tools.',
        'domains':     ['data_science'],
        'layout':      'two_column',
        'style':       'data',
        'default_theme': 'cyan',
        'themes':      ['cyan', 'indigo', 'violet', 'teal', 'blue', 'emerald'],
        'preview_icon': 'fas fa-chart-line',
        'preview_color': '#0891b2',
        'tags':        ['Projects First', 'Skills Grid', 'Publications'],
    },
    'devops_cloud': {
        'label':       'DevOps / Cloud',
        'description': 'Certifications and infrastructure skills front and center. Built for cloud engineers.',
        'domains':     ['devops', 'cybersecurity'],
        'layout':      'sidebar',
        'style':       'technical',
        'default_theme': 'teal',
        'themes':      ['teal', 'cyan', 'emerald', 'slate', 'navy', 'blue'],
        'preview_icon': 'fas fa-cloud',
        'preview_color': '#0d9488',
        'tags':        ['Certifications', 'Tools Grid', 'Infrastructure'],
    },

    # ── Finance & Business ───────────────────────────────────────────────
    'finance_executive': {
        'label':       'Finance Executive',
        'description': 'Conservative and authoritative. Traditional layout trusted by Wall Street recruiters.',
        'domains':     ['finance', 'mba'],
        'layout':      'single',
        'style':       'executive',
        'default_theme': 'navy',
        'themes':      ['navy', 'slate', 'black', 'blue', 'indigo', 'teal'],
        'preview_icon': 'fas fa-chart-bar',
        'preview_color': '#1e3a8a',
        'tags':        ['Banking Ready', 'Conservative', 'Achievement Focus'],
    },
    'mba_consulting': {
        'label':       'MBA / Consulting',
        'description': 'Leadership and impact metrics front and center. Ideal for McKinsey-style applications.',
        'domains':     ['mba', 'finance'],
        'layout':      'single',
        'style':       'consulting',
        'default_theme': 'black',
        'themes':      ['black', 'navy', 'slate', 'indigo', 'blue', 'teal'],
        'preview_icon': 'fas fa-briefcase',
        'preview_color': '#111827',
        'tags':        ['Leadership', 'Metrics Driven', 'Consulting Style'],
    },
    'startup_growth': {
        'label':       'Startup / Growth',
        'description': 'Dynamic and results-driven. Shows impact with numbers. Great for growth roles.',
        'domains':     ['marketing', 'mba', 'web_dev'],
        'layout':      'modern',
        'style':       'startup',
        'default_theme': 'orange',
        'themes':      ['orange', 'amber', 'rose', 'indigo', 'emerald', 'violet'],
        'preview_icon': 'fas fa-rocket',
        'preview_color': '#ea580c',
        'tags':        ['Impact Numbers', 'Fast-paced', 'Results First'],
    },

    # ── Creative & Design ────────────────────────────────────────────────
    'creative_portfolio': {
        'label':       'Creative Portfolio',
        'description': 'Bold header and visual hierarchy. Showcases your creative work and design sensibility.',
        'domains':     ['design', 'marketing'],
        'layout':      'creative',
        'style':       'portfolio',
        'default_theme': 'violet',
        'themes':      ['violet', 'rose', 'orange', 'amber', 'cyan', 'emerald'],
        'preview_icon': 'fas fa-palette',
        'preview_color': '#7c3aed',
        'tags':        ['Portfolio Link', 'Visual First', 'Bold Design'],
    },
    'marketing_digital': {
        'label':       'Digital Marketing',
        'description': 'Highlights campaigns, metrics, and social reach. Perfect for performance marketers.',
        'domains':     ['marketing'],
        'layout':      'modern',
        'style':       'marketing',
        'default_theme': 'rose',
        'themes':      ['rose', 'orange', 'amber', 'violet', 'cyan', 'emerald'],
        'preview_icon': 'fas fa-bullhorn',
        'preview_color': '#e11d48',
        'tags':        ['Campaign Metrics', 'Social Proof', 'ROI Focused'],
    },

    # ── Healthcare & Science ─────────────────────────────────────────────
    'healthcare_clinical': {
        'label':       'Healthcare / Clinical',
        'description': 'Clean and professional. Highlights certifications, clinical experience, and skills.',
        'domains':     ['healthcare'],
        'layout':      'single',
        'style':       'clinical',
        'default_theme': 'teal',
        'themes':      ['teal', 'cyan', 'emerald', 'blue', 'slate', 'indigo'],
        'preview_icon': 'fas fa-heartbeat',
        'preview_color': '#0d9488',
        'tags':        ['Certifications', 'Clinical Hours', 'Professional'],
    },
    'academic_research': {
        'label':       'Academic / Research',
        'description': 'Publications, grants, and research experience. CV-style layout for academia.',
        'domains':     ['research', 'data_science'],
        'layout':      'academic',
        'style':       'cv',
        'default_theme': 'blue',
        'themes':      ['blue', 'slate', 'navy', 'teal', 'indigo', 'black'],
        'preview_icon': 'fas fa-graduation-cap',
        'preview_color': '#1d4ed8',
        'tags':        ['Publications', 'CV Format', 'Research Focus'],
    },

    # ── Classic & Universal ──────────────────────────────────────────────
    'classic_professional': {
        'label':       'Classic Professional',
        'description': 'Timeless two-column layout. Works for any industry. Always safe, always effective.',
        'domains':     ['web_dev', 'finance', 'marketing', 'mba', 'design', 'devops', 'data_science', 'cybersecurity'],
        'layout':      'two_column',
        'style':       'classic',
        'default_theme': 'blue',
        'themes':      ['blue', 'indigo', 'teal', 'slate', 'navy', 'emerald'],
        'preview_icon': 'fas fa-file-alt',
        'preview_color': '#1d4ed8',
        'tags':        ['Universal', 'Safe Choice', 'Any Industry'],
    },
    'executive_premium': {
        'label':       'Executive Premium',
        'description': 'Full-width header with premium feel. For senior roles, directors, and C-suite.',
        'domains':     ['mba', 'finance', 'web_dev', 'devops'],
        'layout':      'executive',
        'style':       'premium',
        'default_theme': 'black',
        'themes':      ['black', 'navy', 'indigo', 'slate', 'teal', 'blue'],
        'preview_icon': 'fas fa-crown',
        'preview_color': '#111827',
        'tags':        ['Senior Roles', 'C-Suite', 'Premium Look'],
    },
}

DOMAIN_LABELS = {
    'web_dev':      'Web Development',
    'data_science': 'Data Science & ML',
    'finance':      'Finance & Banking',
    'mba':          'MBA & Management',
    'marketing':    'Digital Marketing',
    'design':       'UI/UX Design',
    'devops':       'DevOps & Cloud',
    'cybersecurity':'Cybersecurity',
    'healthcare':   'Healthcare',
    'research':     'Academic & Research',
}

def get_templates_for_domain(domain):
    """Return templates recommended for a given domain."""
    return {k: v for k, v in TEMPLATES.items() if domain in v['domains']}

def get_theme(template_key, theme_key=None):
    """Get color theme dict for a template."""
    tmpl = TEMPLATES.get(template_key, TEMPLATES['classic_professional'])
    theme_key = theme_key or tmpl['default_theme']
    return COLOR_THEMES.get(theme_key, COLOR_THEMES['indigo'])

def get_all_templates():
    return TEMPLATES

def get_all_themes():
    return COLOR_THEMES
