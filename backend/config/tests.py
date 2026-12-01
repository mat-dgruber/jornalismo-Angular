# MARK: - Imports & Dependencies
from django.contrib.auth.models import User
from django.test import SimpleTestCase
from rest_framework import status
from rest_framework.test import APIClient


class TestProblemDetailsResponses(SimpleTestCase):
    """Testes do handler RFC 9457 (application/problem+json)."""

    def setUp(self):
        self.client = APIClient()
        self.list_url = "/api/artigos/"

    def _assert_problem(self, response, expected_status):
        self.assertEqual(response.status_code, expected_status)
        self.assertTrue(
            response["Content-Type"].startswith("application/problem+json"),
            f"Content-Type inesperado: {response['Content-Type']}",
        )
        data = response.json()
        for field in ("type", "title", "status", "detail", "instance"):
            self.assertIn(field, data)
        self.assertEqual(data["status"], expected_status)
        return data

    def test_403_retorna_problem_json(self):
        """Garante que erro de permissão use RFC 9457."""
        response = self.client.post(self.list_url, {}, format="json")

        data = self._assert_problem(response, status.HTTP_403_FORBIDDEN)
        self.assertEqual(data["type"], "about:blank")
        self.assertEqual(data["instance"], self.list_url)

    def test_400_retorna_problem_json_com_errors(self):
        """Garante que validação (400) inclua a extensão errors por campo."""
        self.client.force_authenticate(user=User(is_staff=True, is_active=True))
        response = self.client.post(self.list_url, {}, format="json")

        data = self._assert_problem(response, status.HTTP_400_BAD_REQUEST)
        self.assertIsInstance(data.get("errors"), list)
        self.assertGreater(len(data["errors"]), 0)
        self.assertIn("field", data["errors"][0])
        self.assertIn("message", data["errors"][0])
