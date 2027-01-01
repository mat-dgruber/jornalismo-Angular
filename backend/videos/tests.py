import json
from datetime import date
from io import BytesIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from .metadata_extractor import (
    UnsafeUrlError,
    _resolve_and_validate_ip,
    preview_video_metadata,
)
from .models import Video
from .url_utils import (
    build_youtube_oembed_target,
    is_allowed_image_host,
    normalize_video_url,
)

User = get_user_model()


def _make_jpeg_bytes(color=(120, 40, 60), size=(64, 64)) -> bytes:
    buf = BytesIO()
    Image.new("RGB", size, color=color).save(buf, format="JPEG")
    return buf.getvalue()


class VideoUrlUtilsTests(TestCase):
    def test_youtube_watch_preserves_timestamp_and_drops_tracking(self):
        result = normalize_video_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ&si=abc123&t=120s")
        self.assertEqual(result.plataforma, "youtube")
        self.assertEqual(result.formato, "horizontal")
        self.assertEqual(result.url_normalizada, "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=120s")

    def test_youtube_shorts_detected_as_vertical(self):
        result = normalize_video_url("https://youtube.com/shorts/AbCdEf12345?feature=share")
        self.assertEqual(result.plataforma, "youtube")
        self.assertEqual(result.formato, "vertical")
        self.assertEqual(result.url_normalizada, "https://www.youtube.com/shorts/AbCdEf12345")

    def test_youtu_be_normalizes_to_canonical_watch_url(self):
        result = normalize_video_url("https://youtu.be/dQw4w9WgXcQ?si=track")
        self.assertEqual(result.url_normalizada, "https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    def test_instagram_reel_normalizes_and_marks_vertical(self):
        result = normalize_video_url("https://www.instagram.com/reel/C9xAbCdEf12/?igsh=xyz")
        self.assertEqual(result.plataforma, "instagram")
        self.assertEqual(result.formato, "vertical")
        self.assertEqual(result.url_normalizada, "https://www.instagram.com/reel/C9xAbCdEf12/")

    def test_rejects_non_https_and_unsupported_host(self):
        with self.assertRaises(ValueError):
            normalize_video_url("http://www.youtube.com/watch?v=dQw4w9WgXcQ")
        with self.assertRaises(ValueError):
            normalize_video_url("https://evil.example.com/watch?v=dQw4w9WgXcQ")

    def test_image_host_allowlist_requires_leading_dot_for_suffix(self):
        self.assertTrue(is_allowed_image_host("i.ytimg.com"))
        self.assertTrue(is_allowed_image_host("scontent.cdninstagram.com"))
        self.assertTrue(is_allowed_image_host("video.fgru1-1.fna.fbcdn.net"))
        self.assertFalse(is_allowed_image_host("evil-cdninstagram.com"))
        self.assertFalse(is_allowed_image_host("evil-fbcdn.net"))
        self.assertFalse(is_allowed_image_host("cdninstagram.com"))

    def test_oembed_target_rebuilt_from_video_id_only(self):
        self.assertEqual(
            build_youtube_oembed_target("dQw4w9WgXcQ"),
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        )


class VideoSsrfProtectionTests(TestCase):
    @patch("videos.metadata_extractor.socket.getaddrinfo")
    def test_blocks_private_loopback_metadata_and_unspecified_ips(self, mock_getaddrinfo):
        for blocked_ip in ("127.0.0.1", "10.0.0.1", "169.254.169.254", "0.0.0.0", "::1"):  # noqa: S104
            mock_getaddrinfo.return_value = [(2, 1, 6, "", (blocked_ip, 443))]
            with self.assertRaises(UnsafeUrlError):
                _resolve_and_validate_ip("www.youtube.com")

    @patch("videos.metadata_extractor._safe_https_get")
    def test_youtube_preview_success(self, mock_get):
        payload = json.dumps({
            "title": "Entrevista Especial",
            "author_name": "Canal Exemplo",
            "thumbnail_url": "https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg",
        }).encode("utf-8")
        mock_get.return_value = (200, {}, payload, "https://www.youtube.com/oembed")

        preview = preview_video_metadata("https://youtu.be/dQw4w9WgXcQ?si=123")
        self.assertEqual(preview.titulo, "Entrevista Especial")
        self.assertEqual(preview.canal_veiculo, "Canal Exemplo")
        self.assertIsNone(preview.aviso)

    @patch("videos.metadata_extractor._safe_https_get")
    def test_instagram_login_wall_returns_graceful_warning(self, mock_get):
        mock_get.side_effect = UnsafeUrlError("INSTAGRAM_LOGIN_WALL")

        preview = preview_video_metadata("https://www.instagram.com/reel/C9xAbCdEf12/")
        self.assertEqual(preview.plataforma, "instagram")
        self.assertIsNone(preview.titulo)
        self.assertIsNone(preview.thumbnail_url)
        self.assertIsNotNone(preview.aviso)

    @patch("videos.metadata_extractor._safe_https_get")
    def test_instagram_generic_title_rejected(self, mock_get):
        html = b'<meta property="og:title" content="Instagram"><meta property="og:image" content="https://scontent.cdninstagram.com/logo.jpg">'
        mock_get.return_value = (200, {}, html, "https://www.instagram.com/reel/C9xAbCdEf12/")

        preview = preview_video_metadata("https://www.instagram.com/reel/C9xAbCdEf12/")
        self.assertIsNone(preview.titulo)
        self.assertIsNone(preview.thumbnail_url)
        self.assertIsNotNone(preview.aviso)


class VideoApiTests(APITestCase):
    client: APIClient

    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser(
            username="admin_videos",
            email="admin@example.com",
            password=None,
        )
        self.yt_video = Video.objects.create(  # ty: ignore[missing-attribute]
            titulo="Reportagem TV",
            descricao="Participação como repórter na cobertura especial.",
            url_video="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            plataforma="youtube",
            formato="horizontal",
            thumbnail_url="https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg",
            canal_veiculo="TV Exemplo",
            papel="Repórter",
            data_aparicao=date(2026, 5, 10),
            destaque=True,
        )
        self.ig_video = Video.objects.create(  # ty: ignore[missing-attribute]
            titulo="Reel Bastidores",
            descricao="Bastidores da cobertura em evento universitário.",
            url_video="https://www.instagram.com/reel/C9xAbCdEf12/",
            plataforma="instagram",
            formato="vertical",
            canal_veiculo="Instagram",
            papel="Apresentadora",
            data_aparicao=date(2026, 6, 1),
            destaque=False,
        )

    def test_public_list_and_filters(self):
        res_all = self.client.get("/api/videos/")
        self.assertEqual(res_all.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_all.data), 2)

        res_yt = self.client.get("/api/videos/?plataforma=youtube")
        self.assertEqual(len(res_yt.data), 1)
        self.assertEqual(res_yt.data[0]["titulo"], "Reportagem TV")

        res_papel = self.client.get("/api/videos/?papel=Apresentadora")
        self.assertEqual(len(res_papel.data), 1)
        self.assertEqual(res_papel.data[0]["plataforma"], "instagram")

        res_home = self.client.get("/api/videos/?limit=4&priorizar_destaque=true")
        self.assertEqual(res_home.data[0]["titulo"], "Reportagem TV")

    def test_mutations_require_admin_auth(self):
        res_create = self.client.post("/api/videos/", {"titulo": "Sem Auth"}, format="json")
        self.assertIn(res_create.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

        res_preview = self.client.post("/api/videos/preview-metadata/", {"url": "https://youtu.be/dQw4w9WgXcQ"}, format="json")
        self.assertIn(res_preview.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_rejects_duplicate_normalized_url(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.post(
            "/api/videos/",
            {
                "titulo": "Duplicado",
                "descricao": "Tentativa duplicada.",
                "url_video": "https://youtu.be/dQw4w9WgXcQ?si=other",
                "data_aparicao": "2026-07-01",
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        error_fields = [err.get("field") for err in res.data.get("errors", [])]
        self.assertIn("url_video", error_fields)

    @patch("videos.use_cases.download_instagram_cover")
    def test_instagram_create_saves_without_cover_when_download_fails(self, mock_download):
        mock_download.return_value = (None, "Instagram bloqueou o download; vídeo salvo sem capa.")
        self.client.force_authenticate(user=self.admin)

        res = self.client.post(
            "/api/videos/",
            {
                "titulo": "Novo Reel",
                "descricao": "Entrevista rápida no Instagram.",
                "url_video": "https://www.instagram.com/reel/AbCdEf98765/",
                "papel": "Entrevistada",
                "data_aparicao": "2026-07-10",
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertIsNone(res.data["thumbnail_url"])
        self.assertIsNone(res.data["capa_url"])
        self.assertEqual(res.data["aviso_capa"], "Instagram bloqueou o download; vídeo salvo sem capa.")

    def test_update_can_remove_uploaded_image(self):
        self.client.force_authenticate(user=self.admin)
        upload = SimpleUploadedFile("cover.jpg", _make_jpeg_bytes(), content_type="image/jpeg")
        self.ig_video.imagem = upload
        self.ig_video.save()
        self.assertTrue(bool(self.ig_video.imagem))

        res = self.client.patch(
            f"/api/videos/{self.ig_video.slug}/",
            {"remover_imagem": True},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.ig_video.refresh_from_db()
        self.assertFalse(bool(self.ig_video.imagem))

    @patch("videos.views.preview_video_metadata")
    def test_preview_metadata_endpoint_returns_200(self, mock_preview):
        from .metadata_extractor import VideoMetadataPreview

        mock_preview.return_value = VideoMetadataPreview(
            url_normalizada="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            plataforma="youtube",
            formato="horizontal",
            titulo="Título YT",
            thumbnail_url="https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg",
            canal_veiculo="Canal YT",
        )
        self.client.force_authenticate(user=self.admin)
        res = self.client.post(
            "/api/videos/preview-metadata/",
            {"url": "https://youtu.be/dQw4w9WgXcQ"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["titulo"], "Título YT")
        self.assertEqual(res.data["plataforma"], "youtube")

    def test_create_video_allows_empty_descricao(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.post(
            "/api/videos/",
            {
                "titulo": "Vídeo Sem Descrição",
                "descricao": "",
                "url_video": "https://www.youtube.com/watch?v=XyZ12345678",
                "data_aparicao": "2026-08-01",
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["descricao"], "")
