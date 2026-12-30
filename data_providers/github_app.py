"""GitHub App authentication for reading the private BTC data archive."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import jwt
import requests

TOKEN_URL = "https://api.github.com/app/installations/{installation_id}/access_tokens"
TIMEOUT_SECONDS = 20


class GitHubAppAuthError(RuntimeError):
    """Raised when GitHub App credentials cannot mint an installation token."""


def create_installation_token(
    app_id: str,
    installation_id: str,
    private_key: str,
    session: requests.Session | None = None,
    now: datetime | None = None,
) -> str:
    """Create a short-lived installation token using a GitHub App private key."""
    app_id = str(app_id).strip()
    installation_id = str(installation_id).strip()
    private_key = private_key.replace("\\n", "\n").strip()

    if not app_id.isdigit() or not installation_id.isdigit() or not private_key:
        raise ValueError("Valid GitHub App ID, installation ID, and private key are required.")

    issued_at = int((now or datetime.now(timezone.utc)).timestamp())
    payload = {
        "iat": issued_at - 60,
        "exp": issued_at + 540,
        "iss": app_id,
    }
    try:
        app_jwt = jwt.encode(payload, private_key, algorithm="RS256")
        client = session or requests.Session()
        response = client.post(
            TOKEN_URL.format(installation_id=installation_id),
            headers={
                "Authorization": f"Bearer {app_jwt}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        body: Any = response.json()
    except (jwt.PyJWTError, requests.RequestException, ValueError) as exc:
        raise GitHubAppAuthError(
            "GitHub App authentication failed. Check the App ID, installation, private key, and repository permissions."
        ) from exc

    token = body.get("token") if isinstance(body, dict) else None
    if not isinstance(token, str) or not token.strip():
        raise GitHubAppAuthError("GitHub did not return an installation access token.")
    return token
