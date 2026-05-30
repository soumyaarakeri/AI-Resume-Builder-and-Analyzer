"""
AI Service for CareerForge
OpenAI GPT-4 integration with intelligent demo-mode fallback.
"""
import os
import json
import re
from django.conf import settings

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


DOMAIN_CONTEXTS = {
    'data_science':   'data science, machine learning, and AI/ML engineering',
    'web_dev':        'full-stack web development and software engineering',
    'finance':        'finance, investment banking, and financial analysis',
    'mba':            'business strategy, management, and operations leadership',
    'marketing':      'digital marketing, growth hacking, and brand strategy',
    'design':         'UI/UX design, product design, and design systems',
    'devops':         'DevOps, cloud infrastructure, SRE, and platform engineering',
    'cybersecurity':  'cybersecurity, information security, and risk management',
    'general':        'professional development and business',
}

MOCK_SUMMARIES = {
    'data_science': "Results-driven Data Scientist with 4+ years of experience building production ML models and scalable data pipelines. Expert in Python, TensorFlow, and SQL with a track record of increasing model accuracy by 35% and reducing data processing time by 60%. Passionate about translating complex datasets into actionable business insights that drive measurable impact.",
    'web_dev':      "Full-stack Software Engineer with 5+ years delivering high-performance web applications serving millions of users. Proficient in React, Django, and PostgreSQL with expertise in microservices architecture and CI/CD automation. Consistently delivers projects 20% ahead of schedule while maintaining 99.9% system uptime.",
    'finance':      "CFA-level Financial Analyst with 6+ years of experience in investment banking and equity research. Demonstrated ability to build complex financial models, conduct due diligence, and execute M&A transactions totaling $500M+. Known for delivering actionable insights that have driven 18% portfolio outperformance.",
    'mba':          "Dynamic business leader with MBA and 7+ years driving cross-functional transformation initiatives. Led teams of 15+ across P&L management, market expansion, and strategic partnerships generating $12M in incremental revenue. Expert in agile methodologies and data-driven decision making.",
    'devops':       "Senior DevOps Engineer with 5+ years architecting cloud-native infrastructure and automating deployment pipelines. Reduced infrastructure costs 40% through Kubernetes optimization and IaC adoption. Deep expertise in AWS, Terraform, and GitOps workflows supporting 200+ microservices.",
    'default':      "High-performing professional with a strong track record of delivering measurable results in fast-paced environments. Skilled at cross-functional collaboration, strategic problem-solving, and leveraging emerging technologies to drive efficiency gains of 30%+ across multiple initiatives.",
}

MOCK_BULLETS = [
    "Architected and deployed RESTful microservices infrastructure handling 2M+ daily requests with 99.95% uptime",
    "Led cross-functional team of 8 engineers to deliver critical platform migration 3 weeks ahead of schedule",
    "Optimized PostgreSQL queries and Redis caching layer, reducing average API response time from 850ms to 140ms (84% improvement)",
    "Mentored 4 junior engineers through structured code reviews and pair programming, boosting team velocity by 30%",
    "Automated CI/CD pipeline with GitHub Actions, cutting deployment time from 45 minutes to under 6 minutes",
    "Designed and launched A/B testing framework that increased conversion rate by 22% across key user flows",
]


class AIResumeService:
    def __init__(self):
        self.api_key = getattr(settings, 'OPENAI_API_KEY', '')
        self.client = None
        if OPENAI_AVAILABLE and self.api_key:
            self.client = OpenAI(api_key=self.api_key)

    def _call_openai(self, prompt: str, system: str = None, max_tokens: int = 1800) -> str:
        if not self.client:
            return None
        try:
            msgs = []
            if system:
                msgs.append({"role": "system", "content": system})
            msgs.append({"role": "user", "content": prompt})
            resp = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=msgs,
                max_tokens=max_tokens,
                temperature=0.72,
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            print(f"[CareerForge] OpenAI error: {e}")
            return None

    # ── Professional Summary ──────────────────────────────────────────────
    def generate_professional_summary(self, resume_data: dict) -> str:
        domain      = resume_data.get('domain', 'general')
        domain_ctx  = DOMAIN_CONTEXTS.get(domain, DOMAIN_CONTEXTS['general'])
        skills      = resume_data.get('skills', '')
        name        = resume_data.get('full_name', '')
        exp_list    = resume_data.get('work_experience', [])
        yoe         = len(exp_list)
        current     = exp_list[0].get('title', '') if exp_list else ''

        system = """You are an elite resume writer and career coach. Write ATS-optimized professional summaries that:
- Are 3–4 sentences, ~80–100 words
- Start with a strong descriptor + years of experience
- Include 2–3 quantified achievements or key metrics
- End with a value proposition or career goal
- Use industry-specific power keywords
Do NOT use first-person pronouns. Do NOT use clichés like "passionate" or "hardworking"."""

        prompt = f"""Write an ATS-optimized professional summary for:
Domain: {domain_ctx}
Current/recent role: {current or 'professional'}
Years of experience: {yoe or '3+'}
Key skills: {skills or 'Python, SQL, Cloud, Leadership'}

Output ONLY the summary paragraph — no labels, no quotes."""

        result = self._call_openai(prompt, system=system, max_tokens=200)
        if result:
            return result
        return MOCK_SUMMARIES.get(domain, MOCK_SUMMARIES['default'])

    # ── Experience Bullets ────────────────────────────────────────────────
    def optimize_experience_bullets(self, exp: dict, domain: str = 'web_dev') -> list:
        title   = exp.get('title', 'Professional')
        company = exp.get('company', '')
        bullets = exp.get('bullets', [])
        raw     = exp.get('description', '')

        if not bullets and not raw:
            return MOCK_BULLETS[:4]

        original = bullets if bullets else [b for b in raw.split('\n') if b.strip()]

        system = """You are a senior resume writer. Rewrite experience bullets to:
- Start with a strong action verb (Led, Built, Architected, Optimized, Delivered, Reduced, etc.)
- Include specific metrics and quantified impact wherever possible (%, $, time saved, scale)
- Be concise: 15–20 words each
- Be ATS-friendly with domain keywords
Output ONLY the bullet list — one bullet per line, no numbering, no dashes."""

        prompt = f"""Role: {title} at {company}
Domain: {DOMAIN_CONTEXTS.get(domain, 'software engineering')}

Original bullets:
{chr(10).join(original)}

Rewrite each bullet to be more impactful, quantified, and ATS-optimized. Keep the same number of bullets."""

        result = self._call_openai(prompt, system=system, max_tokens=600)
        if result:
            lines = [l.strip().lstrip('•–-').strip() for l in result.split('\n') if l.strip()]
            return lines if lines else MOCK_BULLETS[:len(original)]
        return MOCK_BULLETS[:len(original)] if original else MOCK_BULLETS[:3]

    # ── Skills Optimization ───────────────────────────────────────────────
    def optimize_skills(self, skills_raw: str, domain: str = 'web_dev') -> dict:
        system = """You are a technical recruiter and ATS specialist. Return ONLY a JSON object with keys:
- "optimized_skills": list of strings (cleaned, properly capitalized skills)
- "added_skills": list of strings (1–3 important missing skills for the domain)
- "optimized_skills_string": comma-separated string of all skills

No markdown, no explanation — pure JSON only."""

        prompt = f"""Domain: {DOMAIN_CONTEXTS.get(domain, 'software engineering')}
Current skills: {skills_raw}

Optimize the skills list: fix capitalization, remove duplicates, reorder by relevance, add 2–3 critical missing skills."""

        result = self._call_openai(prompt, system=system, max_tokens=400)
        if result:
            try:
                clean = re.sub(r'```(?:json)?', '', result).strip().rstrip('`')
                data = json.loads(clean)
                return data
            except Exception:
                pass

        skills = [s.strip() for s in skills_raw.split(',') if s.strip()]
        return {
            'optimized_skills': skills,
            'added_skills': [],
            'optimized_skills_string': skills_raw,
        }

    # ── Full Resume Optimization ──────────────────────────────────────────
    def optimize_full_resume(self, resume) -> dict:
        """Run all AI optimizations on a resume object. Returns dict of improvements."""
        resume_data = {
            'full_name':        resume.full_name,
            'domain':           resume.domain,
            'skills':           resume.skills_raw,
            'work_experience':  resume.work_experience_json,
        }

        result = {}

        # 1. Summary
        if not resume.professional_summary:
            result['summary'] = self.generate_professional_summary(resume_data)
        else:
            result['summary'] = resume.professional_summary

        # 2. Experience bullets
        optimized_exp = []
        for exp in resume.work_experience_json:
            bullets = self.optimize_experience_bullets(exp, resume.domain)
            exp_copy = dict(exp)
            exp_copy['bullets'] = bullets
            optimized_exp.append(exp_copy)
        result['work_experience_json'] = optimized_exp

        # 3. Skills
        if resume.skills_raw:
            skills_result = self.optimize_skills(resume.skills_raw, resume.domain)
            result['skills_raw'] = skills_result.get('optimized_skills_string', resume.skills_raw)
        else:
            result['skills_raw'] = resume.skills_raw

        return result


# Singleton instance
try:
    ai_service = AIResumeService()
except Exception:
    ai_service = None