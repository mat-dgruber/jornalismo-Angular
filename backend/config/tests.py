# MARK: - Imports & Dependencies
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase
from PIL import Image
from rest_framework import status
from rest_framework.test import APIClient

from config.image_utils import convert_image_field_to_webp, optimize_image_to_webp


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
        self.client.force_authenticate(user=User(is_staff=True, is_active=True))  # ty: ignore[missing-attribute]
        response = self.client.post(self.list_url, {}, format="json")

        data = self._assert_problem(response, status.HTTP_400_BAD_REQUEST)
        self.assertIsInstance(data.get("errors"), list)
        self.assertGreater(len(data["errors"]), 0)
        self.assertIn("field", data["errors"][0])
        self.assertIn("message", data["errors"][0])


class TestImageWebPConversion(SimpleTestCase):
    """Testes unitários para conversão automática e otimização de capas para WebP."""

    def _make_uploaded_image(self, fmt="JPEG", size=(100, 80), mode="RGB", name="capa.jpg", color=(200, 120, 40)):
        buf = BytesIO()
        Image.new(mode, size, color=color).save(buf, format=fmt)
        buf.seek(0)
        return SimpleUploadedFile(name, buf.read(), content_type=f"image/{fmt.lower()}")

    def test_converte_jpeg_para_webp(self):
        uploaded = self._make_uploaded_image(fmt="JPEG", size=(400, 300), name="foto.jpg")
        result = optimize_image_to_webp(uploaded)

        self.assertIsNotNone(result)
        self.assertTrue(result.name.endswith(".webp"))  # ty: ignore[missing-union-attribute]
        converted = Image.open(result)  # ty: ignore[invalid-argument-type]
        self.assertEqual(converted.format, "WEBP")
        self.assertEqual(converted.size, (400, 300))

    def test_preserva_transparencia_png_em_webp(self):
        uploaded = self._make_uploaded_image(
            fmt="PNG",
            size=(200, 200),
            mode="RGBA",
            name="logo.png",
            color=(200, 120, 40, 128),
        )
        result = optimize_image_to_webp(uploaded)

        self.assertIsNotNone(result)
        self.assertTrue(result.name.endswith(".webp"))  # ty: ignore[missing-union-attribute]
        converted = Image.open(result)  # ty: ignore[invalid-argument-type]
        self.assertEqual(converted.format, "WEBP")
        self.assertEqual(converted.mode, "RGBA")

    def test_redimensiona_imagem_acima_do_limite(self):
        uploaded = self._make_uploaded_image(fmt="JPEG", size=(3200, 2400), name="grande.jpg")
        result = optimize_image_to_webp(uploaded, max_width=1600, max_height=1600)

        self.assertIsNotNone(result)
        converted = Image.open(result)  # ty: ignore[invalid-argument-type]
        self.assertLessEqual(converted.width, 1600)
        self.assertLessEqual(converted.height, 1600)
        self.assertEqual(converted.size, (1600, 1200))

    def test_ignora_campo_vazio_ou_ja_commitado(self):
        class FakeFieldFile:
            def __init__(self, committed):
                self._committed = committed
                self.name = "capas/existente.webp"

            def __bool__(self):
                return True

        self.assertFalse(convert_image_field_to_webp(None))
        self.assertFalse(convert_image_field_to_webp(FakeFieldFile(committed=True)))


class TestAuthAndSanitization(SimpleTestCase):
    """Testes de sanitização XSS (nh3) e contrato RBAC."""

    def test_sanitize_rich_html_remove_script_e_onerror(self):
        from config.sanitization import sanitize_rich_html

        dirty = (
            '<p>Texto <strong class="ok">editorial</strong></p>'
            '<script>alert(1)</script>'
            '<img src="https://example.com/a.jpg" alt="ok" onerror="alert(2)">'
            '<a href="javascript:alert(3)">mal</a>'
            '<a href="https://mariaizabela.com.br" target="_blank">bom</a>'
        )
        cleaned = sanitize_rich_html(dirty)

        self.assertIn("<p>Texto <strong>editorial</strong></p>", cleaned)
        self.assertNotIn("<script", cleaned)
        self.assertNotIn("onerror", cleaned)
        self.assertNotIn("javascript:", cleaned)
        self.assertIn('href="https://mariaizabela.com.br"', cleaned)
        self.assertIn('rel="noopener noreferrer"', cleaned)

    def test_auth_me_exige_autenticacao(self):
        client = APIClient()
        response = client.get("/api/auth/me/")
        self.assertIn(
            response.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )

    def test_auth_me_retorna_papel_admin(self):
        client = APIClient()
        client.force_authenticate(
            user=User(username="u1", email="u1@example.com", is_staff=False, is_active=True)
        )
        resp_user = client.get("/api/auth/me/")
        self.assertEqual(resp_user.status_code, status.HTTP_200_OK)
        self.assertEqual(
            resp_user.json(),
            {"uid": "u1", "email": "u1@example.com", "is_admin": False},
        )

        client.force_authenticate(
            user=User(username="adm", email="adm@example.com", is_staff=True, is_active=True)
        )
        resp_admin = client.get("/api/auth/me/")
        self.assertEqual(resp_admin.status_code, status.HTTP_200_OK)
        self.assertTrue(resp_admin.json()["is_admin"])

    def test_usage_stats_bloqueia_nao_admin(self):
        client = APIClient()
        client.force_authenticate(
            user=User(username="u2", email="u2@example.com", is_staff=False, is_active=True)
        )
        response = client.get("/api/admin/usage/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(response["Content-Type"].startswith("application/problem+json"))
