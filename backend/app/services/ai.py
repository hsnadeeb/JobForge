import json
import re

from app.core.config import settings


def is_available() -> bool:
    if settings.AI_PROVIDER == "google":
        return bool(settings.GEMINI_API_KEY)
    if settings.AI_PROVIDER == "openai":
        return bool(settings.OPENAI_API_KEY)
    return False


def complete(prompt: str, json_mode: bool = False) -> str:
    if settings.AI_PROVIDER == "google":
        return _google_complete(prompt, json_mode)
    if settings.AI_PROVIDER == "openai":
        return _openai_complete(prompt, json_mode)
    raise ValueError(f"Unsupported AI provider: {settings.AI_PROVIDER}")


def _openai_complete(prompt: str, json_mode: bool) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    kwargs = dict(
        model=settings.AI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
    )
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    return client.chat.completions.create(**kwargs).choices[0].message.content


def _google_complete(prompt: str, json_mode: bool) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    model = settings.AI_MODEL
    kwargs: dict = dict(model=model, contents=prompt)
    if json_mode:
        kwargs["config"] = types.GenerateContentConfig(
            response_mime_type="application/json",
        )
    text = client.models.generate_content(**kwargs).text
    return text


def extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
        if match:
            text = match.group(1).strip()
    return json.loads(text)
