# ══════════════════════════════════════════════════════════════════════════════
# GROQ AI HELPER — save as apps/resumes/groq_client.py
# ══════════════════════════════════════════════════════════════════════════════
"""
Central Groq client used by all AI views.
Uses llama-3.3-70b-versatile — better quality and cleaner JSON output.
"""
import os
import re
import json
from groq import Groq


def get_client():
    api_key = os.environ.get('GROQ_API_KEY', '')
    if not api_key:
        raise ValueError(
            'GROQ_API_KEY is not set. Add it to your .env file. '
            'Get a free key at https://console.groq.com'
        )
    return Groq(api_key=api_key)


MODEL      = 'llama-3.3-70b-versatile'   # better JSON compliance
MODEL_FAST = 'llama-3.1-8b-instant'      # for simple/fast tasks


def chat(system_prompt: str, user_prompt: str, temperature: float = 0.5,
         fast: bool = False) -> str:
    """Simple chat wrapper — returns the text response."""
    client = get_client()
    model  = MODEL_FAST if fast else MODEL
    resp   = client.chat.completions.create(
        model=model,
        temperature=temperature,
        max_tokens=4096,
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user',   'content': user_prompt},
        ]
    )
    return resp.choices[0].message.content.strip()


def _extract_json(raw: str) -> str:
    """
    Robustly extract JSON from a response that may contain:
    - markdown code fences: ```json ... ```
    - explanatory text before/after the JSON
    - trailing commas before } or ]
    """
    if not raw or not raw.strip():
        raise ValueError('Empty response from AI model')

    # Strip markdown fences
    raw = re.sub(r'^```(?:json)?\s*', '', raw.strip(), flags=re.MULTILINE)
    raw = re.sub(r'\s*```$', '', raw.strip(), flags=re.MULTILINE)
    raw = raw.strip()

    # Find first { or [ and extract from there
    start = -1
    for i, ch in enumerate(raw):
        if ch in ('{', '['):
            start = i
            break

    if start == -1:
        raise ValueError(f'No JSON found in response. Got: {raw[:200]}')

    raw = raw[start:]

    # Fix trailing commas before } or ] (common LLM mistake)
    raw = re.sub(r',\s*([}\]])', r'\1', raw)

    return raw


def chat_json(system_prompt: str, user_prompt: str,
              temperature: float = 0.2) -> dict | list:
    """
    Chat and parse JSON. Auto-retries once if first attempt fails.
    Handles markdown fences, leading text, trailing commas.
    """
    # First attempt
    raw = chat(system_prompt, user_prompt, temperature)
    try:
        return json.loads(_extract_json(raw))
    except (json.JSONDecodeError, ValueError):
        pass

    # Retry with stricter prompt
    strict_system = (
        system_prompt +
        '\n\nIMPORTANT: Reply with ONLY the raw JSON object. '
        'No markdown, no backticks, no explanation. Start your reply with { or [.'
    )
    raw2 = chat(strict_system, user_prompt, temperature=0.1)
    try:
        return json.loads(_extract_json(raw2))
    except (json.JSONDecodeError, ValueError) as e:
        raise ValueError(
            f'Could not parse AI response as JSON after 2 attempts. '
            f'Error: {e} | Preview: {raw2[:300]}'
        )