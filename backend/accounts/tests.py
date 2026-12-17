from django.core.cache import cache
from rest_framework.test import APITestCase


class AuthFlowTests(APITestCase):
    credentials = {"email": "client@example.com", "password": "Str0ng-Passw0rd!"}

    def setUp(self):
        cache.clear()  # reset throttle counters

    def test_register_login_and_read_profile(self):
        response = self.client.post("/api/auth/register/", self.credentials)
        self.assertEqual(response.status_code, 201)

        token = self.client.post("/api/auth/login/", self.credentials).data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(self.client.get("/api/auth/me/").data["role"], "client")

    def test_role_cannot_be_chosen_at_signup(self):
        self.client.post("/api/auth/register/", {**self.credentials, "role": "admin"})
        token = self.client.post("/api/auth/login/", self.credentials).data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(self.client.get("/api/auth/me/").data["role"], "client")

    def test_profile_requires_authentication(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
