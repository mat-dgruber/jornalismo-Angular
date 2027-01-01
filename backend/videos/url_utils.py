"""URL normalization and strict domain validation for YouTube and Instagram."""

import re
from dataclasses import dataclass
from urllib.parse import parse_qs, urlparse

YOUTUBE_HOSTS = frozenset({
    'youtube.com',
    'www.youtube.com',
    'm.youtube.com',
    'youtu.be',
})

INSTAGRAM_HOSTS = frozenset({
    'instagram.com',
    'www.instagram.com',
})

IMAGE_EXACT_HOSTS = frozenset({
    'i.ytimg.com',
    'img.youtube.com',
})

IMAGE_SUFFIX_HOSTS = (
    '.cdninstagram.com',
    '.fbcdn.net',
)

YOUTUBE_ID_RE = re.compile(r'^[A-Za-z0-9_-]{6,20}$')
INSTAGRAM_CODE_RE = re.compile(r'^[A-Za-z0-9_-]{5,30}$')
TIMESTAMP_RE = re.compile(r'^\d+[smh]?$|^(?:\d+h)?(?:\d+m)?(?:\d+s)?$')


@dataclass(frozen=True)
class NormalizedVideoUrl:
    url_normalizada: str
    plataforma: str
    formato: str
    video_id: str


def is_allowed_image_host(hostname: str | None) -> bool:
    """Validate image CDN host strictly, requiring a leading dot for suffix matching."""
    if not hostname:
        return False
    host = hostname.lower().rstrip('.')
    if host in IMAGE_EXACT_HOSTS:
        return True
    return any(host.endswith(suffix) and len(host) > len(suffix) for suffix in IMAGE_SUFFIX_HOSTS)


def _extract_youtube_timestamp(raw_query: str) -> str | None:
    params = parse_qs(raw_query)
    values = params.get('t') or params.get('start')
    if not values:
        return None
    candidate = values[0].strip()
    if not candidate:
        return None
    if TIMESTAMP_RE.match(candidate):
        return candidate
    return None


def _normalize_youtube(parsed) -> NormalizedVideoUrl:
    host = (parsed.hostname or '').lower().rstrip('.')
    path = parsed.path or ''
    segments = [seg for seg in path.split('/') if seg]
    formato = 'horizontal'
    video_id = None

    if host == 'youtu.be':
        if segments:
            video_id = segments[0]
    elif segments:
        if segments[0] == 'watch':
            video_id = parse_qs(parsed.query).get('v', [None])[0]
        elif segments[0] == 'shorts' and len(segments) >= 2:
            video_id = segments[1]
            formato = 'vertical'
        elif segments[0] in ('live', 'embed') and len(segments) >= 2:
            video_id = segments[1]

    if not video_id or not YOUTUBE_ID_RE.match(video_id):
        raise ValueError("URL do YouTube inválida ou sem identificador de vídeo.")

    timestamp = _extract_youtube_timestamp(parsed.query)
    if formato == 'vertical':
        base = f"https://www.youtube.com/shorts/{video_id}"
        url_normalizada = f"{base}?t={timestamp}" if timestamp else base
    else:
        base = f"https://www.youtube.com/watch?v={video_id}"
        url_normalizada = f"{base}&t={timestamp}" if timestamp else base

    return NormalizedVideoUrl(
        url_normalizada=url_normalizada,
        plataforma='youtube',
        formato=formato,
        video_id=video_id,
    )


def _normalize_instagram(parsed) -> NormalizedVideoUrl:
    path = parsed.path or ''
    segments = [seg for seg in path.split('/') if seg]
    if len(segments) < 2:
        raise ValueError("URL do Instagram inválida. Use um link de Reel (/reel/...) ou Post (/p/...).")

    kind = segments[0].lower()
    code = segments[1]

    if kind in ('reel', 'reels'):
        canonical_kind = 'reel'
        formato = 'vertical'
    elif kind == 'p':
        canonical_kind = 'p'
        formato = 'horizontal'
    else:
        raise ValueError("URL do Instagram não suportada. Use um link de Reel (/reel/...) ou Post (/p/...).")

    if not INSTAGRAM_CODE_RE.match(code):
        raise ValueError("Código do post/reel do Instagram inválido.")

    return NormalizedVideoUrl(
        url_normalizada=f"https://www.instagram.com/{canonical_kind}/{code}/",
        plataforma='instagram',
        formato=formato,
        video_id=code,
    )


def normalize_video_url(raw_url: str) -> NormalizedVideoUrl:
    """Validate and normalize a YouTube or Instagram video URL."""
    if not raw_url or not isinstance(raw_url, str):
        raise ValueError("Informe uma URL de vídeo válida.")

    cleaned = raw_url.strip()
    parsed = urlparse(cleaned)

    if parsed.scheme.lower() != 'https':
        raise ValueError("Apenas URLs HTTPS são permitidas.")

    if parsed.username or parsed.password:
        raise ValueError("URLs com credenciais embutidas não são permitidas.")

    host = (parsed.hostname or '').lower().rstrip('.')
    if not host:
        raise ValueError("Host inválido na URL informada.")

    if host in YOUTUBE_HOSTS:
        return _normalize_youtube(parsed)

    if host in INSTAGRAM_HOSTS:
        return _normalize_instagram(parsed)

    raise ValueError("Plataforma não suportada. Informe um link do YouTube ou Instagram.")


def build_youtube_oembed_target(video_id: str) -> str:
    """Reconstruct the YouTube target URL exclusively from the validated video ID."""
    if not YOUTUBE_ID_RE.match(video_id):
        raise ValueError("ID do YouTube inválido.")
    return f"https://www.youtube.com/watch?v={video_id}"


def build_youtube_fallback_thumbnail(video_id: str) -> str:
    """Build stable external YouTube thumbnail URL."""
    if not YOUTUBE_ID_RE.match(video_id):
        raise ValueError("ID do YouTube inválido.")
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"
