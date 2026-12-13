import os

import requests


def verify_recaptcha(token: str | None) -> bool:
    secret = os.getenv("RECAPTCHA_SECRET_KEY", "").strip()
    if not secret or not isinstance(token, str) or not token.strip():
        return False

    try:
        response = requests.post(
            "https://www.google.com/recaptcha/api/siteverify",
            data={"secret": secret, "response": token.strip()},
            timeout=(3.05, 5),
        )
        response.raise_for_status()
        result = response.json()
        if not isinstance(result, dict):
            return False
        score = float(result.get("score", 0) or 0)
    except (requests.RequestException, ValueError, TypeError):
        return False

    return result.get("success") is True and score >= 0.5
