"""Casos de uso de escrita para o domínio artigos (DDD pragmático)."""

from django.db import transaction

from .models import Artigo


@transaction.atomic
def create_artigo(serializer) -> Artigo:
    return serializer.save()


@transaction.atomic
def update_artigo(serializer) -> Artigo:
    return serializer.save()


@transaction.atomic
def delete_artigo(instance: Artigo) -> None:
    instance.delete()
