"""Casos de uso de escrita para o domínio projetos (DDD pragmático)."""

from django.db import transaction

from .models import Projeto


@transaction.atomic
def create_projeto(serializer) -> Projeto:
    return serializer.save()


@transaction.atomic
def update_projeto(serializer) -> Projeto:
    return serializer.save()


@transaction.atomic
def delete_projeto(instance: Projeto) -> None:
    instance.delete()
