"""Utilitário para geração segura de slugs respeitando max_length do campo."""

from django.utils.text import slugify


def generate_unique_slug(model_cls, value: object, *, field_name: str = "slug", pk=None) -> str:
    """Gera slug único truncado para caber sufixos numéricos em max_length."""
    max_length: int = model_cls._meta.get_field(field_name).max_length
    base = slugify(str(value))[:max_length].strip("-") or "item"
    candidate = base
    counter = 1
    qs = model_cls.objects.all()
    if pk is not None:
        qs = qs.exclude(pk=pk)
    while qs.filter(**{field_name: candidate}).exists():
        suffix = f"-{counter}"
        trimmed_base = base[: max_length - len(suffix)].rstrip("-") or "item"
        candidate = f"{trimmed_base}{suffix}"
        counter += 1
    return candidate
