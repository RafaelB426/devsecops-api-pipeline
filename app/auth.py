import hmac
import os
from typing import Annotated

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

MIN_KEY_LENGTH = 32

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def get_expected_key() -> str:
    key = os.environ.get("API_KEY", "")
    if len(key) < MIN_KEY_LENGTH:
        raise RuntimeError(f"API_KEY must be set to at least {MIN_KEY_LENGTH} characters")
    return key


def require_api_key(key: Annotated[str | None, Security(api_key_header)]) -> None:
    # compare_digest takes the same time wherever the keys differ, so response
    # times do not help an attacker guess the key piece by piece.
    if not hmac.compare_digest((key or "").encode(), get_expected_key().encode()):
        raise HTTPException(
            status_code=401,
            detail="Missing or invalid API key",
            headers={"WWW-Authenticate": "APIKey"},
        )
