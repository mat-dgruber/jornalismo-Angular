"""Casos de uso de escrita para o domínio materiais (DDD pragmático)."""

from django.db import transaction

from .models import Material


@transaction.atomic
def create_material(serializer) -> Material:
    return serializer.save()


@transaction.atomic
def update_material(serializer) -> Material:
    return serializer.save()


@transaction.atomic
def delete_material(instance: Material) -> None:
    instance.delete()
