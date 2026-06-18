"""
ai_engine.py
------------
Optional AI-enhanced answers for the Learn page.

This is OFF by default — the rule-based `faq_engine.py` is the primary
engine and needs no API key, as required by the project brief. If you'd
like to enable AI-generated answers for questions the rule-based engine
doesn't recognise well:

1. Add your key to `.streamlit/secrets.toml`:
       OPENAI_API_KEY = "sk-..."
2. Tick "Use AI-enhanced answers" on the Learn page.

If the key is missing, the request times out, or anything else goes
wrong, the page silently falls back to the rule-based engine — the user
never sees an error.
"""

import json
import requests
import streamlit as st

OPENAI_CHAT_URL = "https://api.openai.com/v1/chat/completions"

SYSTEM_PROMPT = (
    "You are a friendly, plain-English solar energy consultant for Voltsage "
    "Engineering, a UK solar installation company. Answer the customer's question "
    "about residential solar in 3-5 sentences, no jargon (explain any technical term "
    "you must use), with a warm and conversational tone. Then provide 3-5 short bullet "
    "'key takeaways'. Respond ONLY as valid JSON with this exact shape and nothing else: "
    '{"answer": "...", "takeaways": ["...", "..."]}'
)


def is_ai_available() -> bool:
    try:
        return bool(st.secrets.get("OPENAI_API_KEY"))
    except Exception:
        return False


def get_ai_answer(question: str, timeout: int = 12):
    """
    Returns a dict {"answer": str, "takeaways": [str, ...]} on success,
    or None if AI is unavailable/fails for any reason (caller should fall
    back to the rule-based engine).
    """
    try:
        api_key = st.secrets.get("OPENAI_API_KEY")
        if not api_key:
            return None

        response = requests.post(
            OPENAI_CHAT_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": question},
                ],
                "temperature": 0.4,
                "max_tokens": 400,
            },
            timeout=timeout,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        parsed = json.loads(content)

        if "answer" not in parsed or "takeaways" not in parsed:
            return None
        return parsed

    except Exception:
        # Any failure (no key, no internet, bad JSON, rate limit, etc.)
        # silently defers to the rule-based engine — never break the page.
        return None
