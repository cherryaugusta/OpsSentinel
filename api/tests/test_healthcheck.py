from django.test import TestCase
from django.urls import reverse


class HealthCheckTests(TestCase):
    def test_health_endpoint_returns_json(self):
        url = reverse("health")
        resp = self.client.get(url)
        self.assertIn(resp.status_code, (200, 503))
        self.assertEqual(resp["Content-Type"].split(";")[0], "application/json")
        body = resp.json()
        self.assertIn("service", body)
        self.assertIn("dependencies", body)
        self.assertIn("database", body["dependencies"])
        self.assertIn("redis", body["dependencies"])
