"""Casos de uso de escrita para o domínio blog (DDD pragmático)."""

from django.db import transaction

from .models import Post


@transaction.atomic
def create_post(serializer) -> Post:
    return serializer.save()


@transaction.atomic
def update_post(serializer) -> Post:
    return serializer.save()


@transaction.atomic
def delete_post(instance: Post) -> None:
    instance.delete()
