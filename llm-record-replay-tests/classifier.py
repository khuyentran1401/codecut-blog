"""Send a support ticket to an LLM and return its category."""

import os

from openai import OpenAI

MODEL = os.environ.get("MODEL", "mistral-small3.2:24b")
CATEGORIES = {"billing", "bug", "account", "other"}
PROMPT = (
    "Classify the support ticket as billing, bug, account, or other. "
    "Reply with the category only."
)

client = OpenAI(
    base_url=os.environ.get("OPENAI_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.environ.get("OPENAI_API_KEY", "sk-demo-SECRET-key"),
    max_retries=0,
)


def classify_ticket(ticket: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": ticket},
        ],
        temperature=0,
        max_tokens=5,
    )
    reply = response.choices[0].message.content.strip().lower().rstrip(".")
    return reply if reply in CATEGORIES else "other"
