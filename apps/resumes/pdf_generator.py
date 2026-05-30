"""
PDF Generator for CareerForge AI
Renders template partial via Django, then passes the complete HTML
directly to Playwright (headless Chrome) for pixel-perfect PDF output.
"""
import io
from django.template.loader import render_to_string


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


def generate_resume_pdf(resume, template=None, request=None):
    tmpl_key    = template or getattr(resume, 'template', None) or 'classic_professional'
    partial     = _PARTIAL.get(tmpl_key, 'resumes/partials/classic_professional.html')
    resume_html = render_to_string(partial, {'resume': resume})

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 794px;
      background: white;
      -webkit-print-color-adjust: exact !important;
      print-color-adjust: exact !important;
    }}
    @page {{ size: A4; margin: 0; }}
    @media print {{
      * {{ -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
    }}
  </style>
</head>
<body>
{resume_html}
</body>
</html>"""

    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={'width': 794, 'height': 1123})
            page.set_content(full_html, wait_until='domcontentloaded')
            page.wait_for_timeout(500)
            pdf_bytes = page.pdf(
                format='A4',
                print_background=True,
                margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'},
            )
            browser.close()
            return pdf_bytes
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Playwright failed: {e}")
        # Fallback to xhtml2pdf
        from xhtml2pdf import pisa
        buffer = io.BytesIO()
        pisa.CreatePDF(full_html, dest=buffer)
        buffer.seek(0)
        return buffer.read()