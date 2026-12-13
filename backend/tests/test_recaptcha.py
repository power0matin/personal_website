import os
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from services.recaptcha import verify_recaptcha


class RecaptchaTests(unittest.TestCase):
    def test_missing_secret_or_token_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(verify_recaptcha("token"))
        with patch.dict(os.environ, {"RECAPTCHA_SECRET_KEY": "secret"}, clear=True):
            self.assertFalse(verify_recaptcha(None))

    @patch("services.recaptcha.requests.post")
    def test_success_uses_bounded_timeout(self, post):
        response = Mock()
        response.json.return_value = {"success": True, "score": 0.9}
        post.return_value = response
        with patch.dict(os.environ, {"RECAPTCHA_SECRET_KEY": "secret"}):
            self.assertTrue(verify_recaptcha("token"))
        post.assert_called_once_with(
            "https://www.google.com/recaptcha/api/siteverify",
            data={"secret": "secret", "response": "token"},
            timeout=(3.05, 5),
        )

    @patch("services.recaptcha.requests.post", side_effect=requests.Timeout)
    def test_timeout_fails_closed(self, post):
        with patch.dict(os.environ, {"RECAPTCHA_SECRET_KEY": "secret"}):
            self.assertFalse(verify_recaptcha("token"))

    @patch("services.recaptcha.requests.post")
    def test_malformed_provider_response_fails_closed(self, post):
        response = Mock()
        response.json.return_value = ["not", "an", "object"]
        post.return_value = response
        with patch.dict(os.environ, {"RECAPTCHA_SECRET_KEY": "secret"}):
            self.assertFalse(verify_recaptcha("token"))


if __name__ == "__main__":
    unittest.main()
