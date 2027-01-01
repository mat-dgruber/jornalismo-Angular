"""Hardened metadata extraction and safe cover download for YouTube and Instagram."""

import http.client
import ipaddress
import json
import logging
import re
import socket
import ssl
from dataclasses import dataclass
from html import unescape
from io import BytesIO
from urllib.parse import quote, urljoin, urlparse

from django.core.files.base import ContentFile
from PIL import Image, UnidentifiedImageError

from .url_utils import (
    INSTAGRAM_HOSTS,
    YOUTUBE_HOSTS,
    build_youtube_fallback_thumbnail,
    build_youtube_oembed_target,
    is_allowed_image_host,
    normalize_video_url,
)

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT_SECONDS = 5
MAX_HTML_BYTES = 512 * 1024
MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_REDIRECTS = 2
USER_AGENT = "Mozilla/5.0 (compatible; MariaIzabelaPortalBot/1.0)"
ALLOWED_IMAGE_FORMATS = frozenset({"JPEG", "PNG", "WEBP"})

OG_TITLE_RE = re.compile(
    r'<meta[^>]+(?:property|name)=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']',
    re.IGNORECASE,
)
OG_TITLE_ALT_RE = re.compile(
    r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']og:title["\']',
    re.IGNORECASE,
)
OG_IMAGE_RE = re.compile(
    r'<meta[^>]+(?:property|name)=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
    re.IGNORECASE,
)
OG_IMAGE_ALT_RE = re.compile(
    r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']og:image["\']',
    re.IGNORECASE,
)
GENERIC_INSTAGRAM_TITLES = frozenset({"instagram", "entrar • instagram", "login • instagram"})


@dataclass(frozen=True)
class VideoMetadataPreview:
    url_normalizada: str
    plataforma: str
    formato: str
    titulo: str | None = None
    thumbnail_url: str | None = None
    canal_veiculo: str | None = None
    capa_baixada_automaticamente: bool = False
    aviso: str | None = None


class UnsafeUrlError(ValueError):
    """Raised when a URL violates SSRF protections."""


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    """HTTPSConnection that connects directly to a pre-validated IP while preserving TLS SNI/verify."""

    def __init__(self, host: str, pinned_ip: str, port: int = 443, timeout: float = REQUEST_TIMEOUT_SECONDS):
        context = ssl.create_default_context()
        super().__init__(host=host, port=port, timeout=timeout, context=context)
        self._pinned_ip = pinned_ip

    def connect(self):
        raw_sock = socket.create_connection(
            (self._pinned_ip, self.port),
            self.timeout,
            self.source_address,  # ty: ignore[missing-attribute]
        )
        try:
            self.sock = self._context.wrap_socket(raw_sock, server_hostname=self.host)  # ty: ignore[missing-attribute]
        except Exception:
            raw_sock.close()
            raise


def _resolve_and_validate_ip(hostname: str) -> str:
    """Resolve DNS once and reject any private, loopback, link-local, reserved or unspecified IP."""
    try:
        infos = socket.getaddrinfo(hostname, 443, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise UnsafeUrlError(f"Não foi possível resolver o host '{hostname}'.") from exc

    if not infos:
        raise UnsafeUrlError(f"Nenhum endereço IP retornado para '{hostname}'.")

    validated_ip = None
    for info in infos:
        ip_str = info[4][0]
        ip_obj = ipaddress.ip_address(ip_str)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or ip_obj.is_unspecified
        ):
            raise UnsafeUrlError("Endereço de destino bloqueado por política de segurança (SSRF).")
        if validated_ip is None:
            validated_ip = ip_str

    if validated_ip is None:
        raise UnsafeUrlError(f"Nenhum endereço IP válido para '{hostname}'.")
    return str(validated_ip)


def _is_allowed_page_host(hostname: str | None) -> bool:
    if not hostname:
        return False
    host = hostname.lower().rstrip('.')
    return host in YOUTUBE_HOSTS or host in INSTAGRAM_HOSTS


def _read_bounded_body(resp, headers: dict[str, str], max_bytes: int) -> bytes:
    content_length = headers.get('content-length')
    if content_length and content_length.isdigit() and int(content_length) > max_bytes:
        raise ValueError("Conteúdo remoto excede o limite máximo permitido.")

    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = resp.read(65536)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise ValueError("Conteúdo remoto excede o limite máximo permitido.")
        chunks.append(chunk)
    return b"".join(chunks)


def _resolve_redirect_url(current_url: str, headers: dict[str, str], allow_instagram_login_check: bool) -> str | None:
    location = headers.get('location')
    if not location:
        return None
    next_url = urljoin(current_url, location)
    if allow_instagram_login_check and '/accounts/login' in next_url.lower():
        raise UnsafeUrlError("INSTAGRAM_LOGIN_WALL")
    return next_url


def _safe_https_get(
    url: str,
    *,
    host_validator,
    max_bytes: int,
    accept: str,
    timeout: float = REQUEST_TIMEOUT_SECONDS,
    allow_instagram_login_check: bool = False,
) -> tuple[int, dict[str, str], bytes, str]:
    """Perform an SSRF-safe HTTPS GET with IP pinning, manual redirect checks and bounded reads."""
    current_url = url

    for _ in range(MAX_REDIRECTS + 1):
        parsed = urlparse(current_url)
        if parsed.scheme.lower() != 'https':
            raise UnsafeUrlError("Apenas redirecionamentos HTTPS são permitidos.")

        hostname = (parsed.hostname or '').lower().rstrip('.')
        if not host_validator(hostname):
            raise UnsafeUrlError(f"Host não permitido: {hostname}")

        pinned_ip = _resolve_and_validate_ip(hostname)
        path = f"{parsed.path or '/'}?{parsed.query}" if parsed.query else (parsed.path or '/')

        conn = _PinnedHTTPSConnection(hostname, pinned_ip, port=443, timeout=timeout)
        try:
            conn.request(
                "GET",
                path,
                headers={
                    "Host": hostname,
                    "User-Agent": USER_AGENT,
                    "Accept": accept,
                    "Connection": "close",
                },
            )
            resp = conn.getresponse()
            headers = {k.lower(): v for k, v in resp.getheaders()}
            if resp.status in (301, 302, 303, 307, 308):
                next_url = _resolve_redirect_url(current_url, headers, allow_instagram_login_check)
                if not next_url:
                    return resp.status, headers, b"", current_url
                current_url = next_url
                continue

            return resp.status, headers, _read_bounded_body(resp, headers, max_bytes), current_url
        finally:
            conn.close()

    raise ValueError("Número máximo de redirecionamentos excedido.")


def _extract_meta(html_text: str, primary_re: re.Pattern, alt_re: re.Pattern) -> str | None:
    match = primary_re.search(html_text) or alt_re.search(html_text)
    if not match:
        return None
    value = unescape(match.group(1)).strip()
    return value or None


def _is_generic_instagram_title(title: str | None) -> bool:
    if not title:
        return True
    normalized = title.strip().lower()
    return normalized in GENERIC_INSTAGRAM_TITLES or normalized == 'instagram'


def _fetch_youtube_preview(url_normalizada: str, formato: str, video_id: str) -> VideoMetadataPreview:
    target = build_youtube_oembed_target(video_id)
    oembed_url = f"https://www.youtube.com/oembed?url={quote(target, safe='')}&format=json"
    fallback_thumb = build_youtube_fallback_thumbnail(video_id)

    try:
        status, _, body, _ = _safe_https_get(
            oembed_url,
            host_validator=lambda h: h == 'www.youtube.com',
            max_bytes=64 * 1024,
            accept="application/json",
        )
        if status != 200:
            return VideoMetadataPreview(
                url_normalizada=url_normalizada,
                plataforma='youtube',
                formato=formato,
                thumbnail_url=fallback_thumb,
                aviso="Não foi possível ler o título do YouTube automaticamente. Preencha manualmente.",
            )

        data = json.loads(body.decode('utf-8', errors='replace'))
        titulo = (data.get('title') or '').strip() or None
        canal = (data.get('author_name') or '').strip() or None
        thumb = (data.get('thumbnail_url') or '').strip() or fallback_thumb

        thumb_host = urlparse(thumb).hostname
        if not is_allowed_image_host(thumb_host):
            thumb = fallback_thumb

        return VideoMetadataPreview(
            url_normalizada=url_normalizada,
            plataforma='youtube',
            formato=formato,
            titulo=titulo,
            thumbnail_url=thumb,
            canal_veiculo=canal,
        )
    except (OSError, http.client.HTTPException, ValueError, json.JSONDecodeError) as exc:
        logger.warning("YouTube oEmbed preview failed for %s: %s", video_id, exc)
        return VideoMetadataPreview(
            url_normalizada=url_normalizada,
            plataforma='youtube',
            formato=formato,
            thumbnail_url=fallback_thumb,
            aviso="Tempo esgotado ou falha ao consultar o YouTube. Preencha o título manualmente.",
        )


def _fetch_instagram_og(url_normalizada: str) -> tuple[str | None, str | None, str | None]:
    """Return (titulo, og_image_url, aviso) from Instagram Open Graph tags."""
    try:
        status, _, body, final_url = _safe_https_get(
            url_normalizada,
            host_validator=_is_allowed_page_host,
            max_bytes=MAX_HTML_BYTES,
            accept="text/html,application/xhtml+xml",
            allow_instagram_login_check=True,
        )
        if '/accounts/login' in final_url.lower() or status in (401, 403, 429):
            return (
                None,
                None,
                "O Instagram bloqueou a leitura automática. Preencha o título e envie uma capa manualmente.",
            )
        if status != 200:
            return (
                None,
                None,
                "Não foi possível acessar o post do Instagram automaticamente. Preencha os dados manualmente.",
            )

        html_text = body.decode('utf-8', errors='replace')
        raw_title = _extract_meta(html_text, OG_TITLE_RE, OG_TITLE_ALT_RE)
        raw_image = _extract_meta(html_text, OG_IMAGE_RE, OG_IMAGE_ALT_RE)

        if _is_generic_instagram_title(raw_title):
            return (
                None,
                None,
                "O Instagram bloqueou a leitura automática. Preencha o título e envie uma capa manualmente.",
            )

        if raw_image:
            parsed_img = urlparse(raw_image)
            if parsed_img.scheme.lower() != 'https' or not is_allowed_image_host(parsed_img.hostname):
                raw_image = None

        aviso = None
        if not raw_image:
            aviso = "Título recuperado, mas não foi possível obter a capa automaticamente. Envie uma imagem se desejar."

        return raw_title, raw_image, aviso
    except UnsafeUrlError as exc:
        if str(exc) == "INSTAGRAM_LOGIN_WALL":
            return (
                None,
                None,
                "O Instagram bloqueou a leitura automática. Preencha o título e envie uma capa manualmente.",
            )
        logger.warning("Blocked Instagram URL preview: %s", exc)
        return None, None, "Não foi possível ler automaticamente o Instagram. Preencha os dados manualmente."
    except (OSError, http.client.HTTPException, ValueError) as exc:
        logger.warning("Instagram preview failed for %s: %s", url_normalizada, exc)
        return (
            None,
            None,
            "O Instagram não respondeu a tempo. Preencha o título e envie uma capa manualmente.",
        )


def download_instagram_cover(video_url: str) -> tuple[ContentFile | None, str | None]:
    """Attempt to fetch the Instagram og:image and return a validated image ContentFile."""
    _, og_image_url, aviso = _fetch_instagram_og(video_url)
    if not og_image_url:
        return None, aviso or "Capa do Instagram indisponível no momento; vídeo salvo sem capa."

    try:
        status, _, img_bytes, _ = _safe_https_get(
            og_image_url,
            host_validator=is_allowed_image_host,
            max_bytes=MAX_IMAGE_BYTES,
            accept="image/jpeg,image/png,image/webp",
        )
        if status != 200 or not img_bytes:
            return None, "Não foi possível baixar a capa do Instagram; vídeo salvo sem capa."

        with Image.open(BytesIO(img_bytes)) as img:
            if img.format not in ALLOWED_IMAGE_FORMATS:
                return None, "Formato de capa não suportado; vídeo salvo sem capa."

        return ContentFile(img_bytes, name="instagram-cover.jpg"), None
    except (UnidentifiedImageError, OSError, ValueError, UnsafeUrlError) as exc:
        logger.warning("Instagram cover download failed for %s: %s", video_url, exc)
        return None, "Não foi possível baixar a capa do Instagram; vídeo salvo sem capa."


def preview_video_metadata(raw_url: str) -> VideoMetadataPreview:
    """Validate URL and fetch preview metadata safely without throwing on upstream blocks."""
    normalized = normalize_video_url(raw_url)

    if normalized.plataforma == 'youtube':
        return _fetch_youtube_preview(
            normalized.url_normalizada,
            normalized.formato,
            normalized.video_id,
        )

    titulo, og_image_url, aviso = _fetch_instagram_og(normalized.url_normalizada)
    return VideoMetadataPreview(
        url_normalizada=normalized.url_normalizada,
        plataforma='instagram',
        formato=normalized.formato,
        titulo=titulo,
        thumbnail_url=og_image_url,
        canal_veiculo='Instagram',
        capa_baixada_automaticamente=False,
        aviso=aviso,
    )
