import unittest
from datetime import datetime, timezone
from unittest.mock import Mock, patch

import requests

from data_providers.github_app import (
    GitHubAppAuthError,
    create_installation_token,
)


class GitHubAppAuthTests(unittest.TestCase):
    @patch("data_providers.github_app.jwt.encode", return_value="signed-app-jwt")
    def test_mints_installation_token_with_app_jwt(self, encode):
        response = Mock()
        response.json.return_value = {"token": "installation-token"}
        response.raise_for_status.return_value = None
        session = Mock()
        session.post.return_value = response
        now = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)

        token = create_installation_token(
            "12345", "67890", "-----BEGIN PRIVATE KEY-----\\nkey\\n-----END PRIVATE KEY-----",
            session=session, now=now,
        )

        self.assertEqual(token, "installation-token")
        encode.assert_called_once()
        payload = encode.call_args.args[0]
        self.assertEqual(payload["iss"], "12345")
        self.assertEqual(payload["iat"], int(now.timestamp()) - 60)
        self.assertEqual(payload["exp"], int(now.timestamp()) + 540)
        self.assertEqual(encode.call_args.kwargs["algorithm"], "RS256")
        args = session.post.call_args
        self.assertEqual(args.args[0], "https://api.github.com/app/installations/67890/access_tokens")
        self.assertEqual(args.kwargs["headers"]["Authorization"], "Bearer signed-app-jwt")

    def test_rejects_invalid_credentials_before_network_call(self):
        with self.assertRaises(ValueError):
            create_installation_token("not-an-id", "67890", "private-key")

    @patch("data_providers.github_app.jwt.encode", return_value="signed-app-jwt")
    def test_wraps_github_api_failure(self, _encode):
        session = Mock()
        session.post.side_effect = requests.HTTPError("forbidden")
        with self.assertRaises(GitHubAppAuthError):
            create_installation_token("12345", "67890", "private-key", session=session)

    @patch("data_providers.github_app.jwt.encode", return_value="signed-app-jwt")
    def test_rejects_missing_token_in_response(self, _encode):
        response = Mock()
        response.json.return_value = {}
        response.raise_for_status.return_value = None
        session = Mock()
        session.post.return_value = response
        with self.assertRaises(GitHubAppAuthError):
            create_installation_token("12345", "67890", "private-key", session=session)


if __name__ == "__main__":
    unittest.main()
