"""Casos de uso de escrita para o domínio videos (DDD pragmático)."""

import logging

from django.db import transaction

from .metadata_extractor import download_instagram_cover
from .models import Video

logger = logging.getLogger(__name__)


def _schedule_storage_delete(storage, file_name: str | None) -> None:
    if not file_name:
        return

    def _delete() -> None:
        try:
            storage.delete(file_name)
        except (OSError, RuntimeError, ValueError) as exc:
            logger.warning("Failed to delete orphaned video cover %s: %s", file_name, exc)

    transaction.on_commit(_delete)


@transaction.atomic
def create_video(serializer) -> Video:
    serializer.validated_data.pop('remover_imagem', None)
    plataforma = serializer.validated_data.get('plataforma')
    has_manual_image = bool(serializer.validated_data.get('imagem'))
    aviso_capa = None

    if plataforma == 'instagram' and not has_manual_image:
        cover_file, aviso_capa = download_instagram_cover(serializer.validated_data['url_video'])
        if cover_file is not None:
            serializer.validated_data['imagem'] = cover_file
            aviso_capa = None

    instance = serializer.save()
    instance._aviso_capa = aviso_capa
    return instance


@transaction.atomic
def update_video(serializer) -> Video:
    remover_imagem = bool(serializer.validated_data.pop('remover_imagem', False))
    instance: Video = serializer.instance
    old_storage = instance.imagem.storage if instance.imagem else None
    old_name = instance.imagem.name if instance.imagem else None
    has_new_image = 'imagem' in serializer.validated_data and serializer.validated_data['imagem'] is not None

    if remover_imagem and not has_new_image:
        serializer.validated_data['imagem'] = None

    updated = serializer.save()

    if old_name and (has_new_image or remover_imagem) and updated.imagem.name != old_name:
        _schedule_storage_delete(old_storage, old_name)

    return updated


@transaction.atomic
def delete_video(instance: Video) -> None:
    storage = instance.imagem.storage if instance.imagem else None
    file_name = instance.imagem.name if instance.imagem else None
    instance.delete()
    _schedule_storage_delete(storage, file_name)
