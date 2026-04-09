import json
import os

import requests
from dotenv import load_dotenv

from prompts import SYSTEM_PROMPT, build_user_message

load_dotenv()


class ScreeningParseError(ValueError):
    """Raised when Claude returns non-JSON output."""

    def __init__(self, message: str, raw_response: str):
        super().__init__(message)
        self.raw_response = raw_response


class ScreeningAPIError(RuntimeError):
    """Raised when the LLM provider returns an API error."""

    def __init__(self, message: str, status_code: int | None = None, raw_response: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.raw_response = raw_response


def normalize_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        text_parts = []
        for item in value:
            if isinstance(item, str):
                text_parts.append(item)
            elif isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    text_parts.append(text)
        return "\n".join(part for part in text_parts if part).strip()
    return str(value)


def call_openrouter(api_key: str, model: str, system_prompt: str, user_message: str, max_tokens: int):
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "max_tokens": max_tokens,
            "temperature": 0,
        },
        timeout=120,
    )
    if not response.ok:
        raw_response = response.text.strip()
        error_message = f"OpenRouter request failed with status {response.status_code}."
        try:
            error_payload = response.json()
            api_error = error_payload.get("error", {})
            provider_message = api_error.get("message")
            if provider_message:
                error_message = f"OpenRouter error {response.status_code}: {provider_message}"
        except ValueError:
            pass

        raise ScreeningAPIError(
            error_message,
            status_code=response.status_code,
            raw_response=raw_response,
        )

    payload = response.json()
    choices = payload.get("choices") or []
    if not choices:
        raise ScreeningAPIError(
            "OpenRouter returned no choices in the response.",
            raw_response=json.dumps(payload),
        )

    message = choices[0].get("message") or {}
    raw = normalize_text(message.get("content"))
    if not raw:
        raw = normalize_text(choices[0].get("text"))

    return raw.strip(), payload


def extract_json_object(raw: str) -> str:
    """Extract the first complete top-level JSON object from a raw string."""
    start = raw.find("{")
    if start == -1:
        return raw

    depth = 0
    in_string = False
    escape = False

    for index in range(start, len(raw)):
        char = raw[index]

        if in_string:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == '"':
                in_string = False
            continue

        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return raw[start:index + 1]

    return raw[start:].strip()


def parse_screening_response(raw: str) -> dict:
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()
    raw = extract_json_object(raw)

    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ScreeningParseError(
            f"Failed to parse Claude response as JSON.\nError: {exc}",
            raw_response=raw,
        ) from exc


def run_single_candidate_screening(
    role: str,
    jd: str,
    must_haves: str,
    weights: dict,
    candidate: dict,
) -> dict:
    """Evaluate one candidate at a time for more stable, traceable output."""
    user_message = build_user_message(role, jd, must_haves, weights, [candidate])
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")
    fallback_model = os.getenv("OPENROUTER_FALLBACK_MODEL", "openai/gpt-4o-mini")
    max_tokens = int(os.getenv("OPENROUTER_MAX_TOKENS", "1000"))

    raw, payload = call_openrouter(api_key, model, SYSTEM_PROMPT, user_message, max_tokens)
    if not raw and fallback_model and fallback_model != model:
        raw, payload = call_openrouter(api_key, fallback_model, SYSTEM_PROMPT, user_message, max_tokens)

    if not raw:
        raise ScreeningAPIError(
            f"OpenRouter returned an empty response body for {candidate.get('label', 'the candidate')}.",
            raw_response=json.dumps(payload),
        )

    parsed = parse_screening_response(raw)
    results = parsed.get("results")
    if not isinstance(results, list) or not results:
        raise ScreeningParseError(
            "Claude response JSON did not contain a non-empty 'results' array.",
            raw_response=json.dumps(parsed),
        )

    result = dict(results[0])
    result["label"] = candidate.get("label", result.get("label"))
    return result


def run_screening(role: str, jd: str, must_haves: str, weights: dict, candidates: list[dict]) -> dict:
    """
    Evaluate candidates one-by-one via OpenRouter and return a stable results payload.
    """
    results = []
    for candidate in candidates:
        results.append(
            run_single_candidate_screening(
                role=role,
                jd=jd,
                must_haves=must_haves,
                weights=weights,
                candidate=candidate,
            )
        )
    return {"results": results}
