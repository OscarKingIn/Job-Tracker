from typing import Dict, Any, Optional
from openai import OpenAI
from .config import OPENAI_API_KEY, OPENAI_MODEL, has_openai

def _client() -> Optional[OpenAI]:
    if not has_openai():
        return None
    return OpenAI(api_key=OPENAI_API_KEY)

def suggest_next_steps(app_data: Dict[str, Any]) -> str:
    """
    Returns a concise, actionable suggestion for what to do next with this application.
    """
    if not has_openai():
        return "AI is disabled (no OPENAI_API_KEY found in .env)."

    client = _client()
    system = (
        "You are a pragmatic career coach. Provide one or two actionable, concise next steps. "
        "Prioritize follow-ups, networking, preparation, or timeline management based on status."
    )
    user = f"""
Company: {app_data.get('company')}
Role: {app_data.get('role')}
Status: {app_data.get('status')}
Applied Date: {app_data.get('applied_date')}
Deadline: {app_data.get('deadline')}
Notes: {app_data.get('notes')}
Link: {app_data.get('link')}
Location: {app_data.get('location')}
    """.strip()

    try:
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": f"Based on this application, what should I do next? Keep it under 120 words.\n\n{user}"}
            ],
            max_tokens=250,
            temperature=0.3,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"AI suggestion error: {e}"

def draft_followup_email(app_data: Dict[str, Any]) -> str:
    """
    Returns a short, professional follow-up email template.
    """
    if not has_openai():
        return "AI is disabled (no OPENAI_API_KEY found in .env)."

    client = _client()
    system = (
        "You are an expert at writing concise, professional emails for job applications."
    )
    user = f"""
Company: {app_data.get('company')}
Role: {app_data.get('role')}
Status: {app_data.get('status')}
Notes: {app_data.get('notes')}
    """.strip()

    try:
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": f"Draft a brief follow-up email for this application. Keep it under 160 words. Include a subject line.\n\n{user}"}
            ],
            max_tokens=300,
            temperature=0.4,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"AI email error: {e}"
