from django.core.cache import cache
from rest_framework.test import APITestCase

from accounts.models import User

from .models import Service


class QuoteFlowTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.admin = User.objects.create_superuser("admin@example.com", "x-Str0ng-pass!")
        self.owner = User.objects.create_user("owner@example.com", "x-Str0ng-pass!")
        self.other = User.objects.create_user("other@example.com", "x-Str0ng-pass!")
        service = Service.objects.first()
        self.client.force_authenticate(self.owner)
        data = {"service": service.id, "title": "My shop", "description": "Online store"}
        self.url = f"/api/quotes/{self.client.post('/api/quotes/', data).data['id']}/"
        self.estimate = {"price": "500.00", "days": 10, "scope": "Catalog and cart"}

    def accept_quote(self):
        self.client.force_authenticate(self.admin)
        self.client.post(self.url + "estimate/", self.estimate)
        self.client.force_authenticate(self.owner)
        return self.client.post(self.url + "accept/")

    def test_full_flow(self):
        project = f"/api/projects/{self.accept_quote().data['project_id']}/"
        self.assertEqual(self.client.post(project + "messages/", {"body": "Hi"}).status_code, 201)
        self.client.force_authenticate(self.admin)
        milestone = self.client.post(project + "milestones/", {"title": "Design"}).data["id"]
        response = self.client.patch(f"{project}milestones/{milestone}/", {"done": True})
        self.assertTrue(response.data["done"])

    def test_other_client_sees_nothing(self):
        project_id = self.accept_quote().data["project_id"]
        self.client.force_authenticate(self.other)
        for url in (self.url, f"/api/projects/{project_id}/", f"/api/projects/{project_id}/messages/"):
            self.assertEqual(self.client.get(url).status_code, 404)

    def test_client_cannot_price_own_quote(self):
        self.assertEqual(self.client.post(self.url + "estimate/", self.estimate).status_code, 403)

    def test_cannot_accept_early_or_twice(self):
        self.assertEqual(self.client.post(self.url + "accept/").status_code, 409)
        self.assertEqual(self.accept_quote().status_code, 201)
        self.assertEqual(self.client.post(self.url + "accept/").status_code, 409)

    def test_services_public_quotes_private(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/services/").status_code, 200)
        self.assertEqual(self.client.get("/api/quotes/").status_code, 401)
