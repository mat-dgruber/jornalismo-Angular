"""Sanitização server-side de HTML rico (Quill) contra XSS."""

from __future__ import annotations

try:
    import nh3
except ImportError:  # pragma: no cover - fallback defensivo somente se nh3 faltar
    nh3 = None

ALLOWED_TAGS: set[str] = {
    "p",
    "br",
    "strong",
    "b",
    "em",
    "i",
    "u",
    "s",
    "blockquote",
    "pre",
    "code",
    "ul",
    "ol",
    "li",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "a",
    "img",
    "span",
    "div",
    "hr",
    "figure",
    "figcaption",
}

ALLOWED_ATTRIBUTES: dict[str, set[str]] = {
    "a": {"href", "title", "target"},
    "img": {"src", "alt", "title", "width", "height"},
    "code": {"class"},
    "pre": {"class"},
    "span": {"class"},
    "div": {"class"},
    "p": {"class"},
}

ALLOWED_URL_SCHEMES: set[str] = {"http", "https", "mailto"}


def sanitize_rich_html(html: str | None) -> str:
    """Remove tags/atributos/schemes perigosos mantendo formatação editorial segura."""
    if not html:
        return ""
    if nh3 is None:
        raise RuntimeError(
            "Dependência obrigatória 'nh3' não instalada para sanitização HTML."
        )
    return nh3.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        url_schemes=ALLOWED_URL_SCHEMES,
        link_rel="noopener noreferrer",
    )
