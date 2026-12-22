from unittest.mock import patch

from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITestCase

from accounts.models import User

from .ai import GeminiDraft
from .models import QuoteRequest, Service


@override_settings(GEMINI_API_KEY="test-key")
class AIDraftTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.service = Service.objects.get(name="Landing page")  # base 150 USD, 5 days
        self.client_user = User.objects.create_user("c@example.com", "x-Str0ng-pass!")
        self.admin = User.objects.create_superuser("a@example.com", "x-Str0ng-pass!")
        self.payload = {"service": self.service.id, "title": "Shop", "description": "A small shop"}

    def fake(self, **overrides):
        data = dict(summary="Shop", features=["Cart"], days=7, price=300.0) | overrides
        return patch("quotes.ai._call_gemini", return_value=GeminiDraft(**data))

    def test_preview_returns_draft_and_saves_nothing(self):
        self.client.force_authenticate(self.client_user)
        with self.fake():
            response = self.client.post("/api/quotes/preview/", self.payload)
        self.assertEqual((response.status_code, response.data["source"]), (200, "ai"))
        self.assertEqual(QuoteRequest.objects.count(), 0)

    def test_model_output_is_clamped(self):
        self.client.force_authenticate(self.client_user)
        with self.fake(price=999999, days=9999, features=["x"] * 50):
            data = self.client.post("/api/quotes/preview/", self.payload).data
        self.assertEqual((str(data["price"]), data["days"], len(data["features"])), ("750.00", 20, 8))

    def test_failure_falls_back_to_baseline(self):
        self.client.force_authenticate(self.client_user)
        with patch("quotes.ai._call_gemini", side_effect=RuntimeError("quota")):
            data = self.client.post("/api/quotes/preview/", self.payload).data
        self.assertEqual((data["source"], str(data["price"])), ("baseline", "150.00"))

    @override_settings(GEMINI_API_KEY="")
    def test_without_key_uses_baseline(self):
        self.client.force_authenticate(self.client_user)
        self.assertEqual(self.client.post("/api/quotes/preview/", self.payload).data["source"], "baseline")

    def test_preview_requires_login_and_is_rate_limited(self):
        self.assertEqual(self.client.post("/api/quotes/preview/", self.payload).status_code, 401)
        self.client.force_authenticate(self.client_user)
        with self.fake():
            codes = [self.client.post("/api/quotes/preview/", self.payload).status_code for _ in range(6)]
        self.assertEqual(codes, [200] * 5 + [429])

    def test_suggest_is_admin_only(self):
        quote = QuoteRequest.objects.create(client=self.client_user, service=self.service, title="t", description="d")
        self.client.force_authenticate(self.client_user)
        self.assertEqual(self.client.post(f"/api/quotes/{quote.id}/suggest/").status_code, 403)
        self.client.force_authenticate(self.admin)
        with self.fake():
            self.assertEqual(self.client.post(f"/api/quotes/{quote.id}/suggest/").status_code, 200)
