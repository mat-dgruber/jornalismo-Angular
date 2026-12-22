from rest_framework import permissions, viewsets

from config.permissions import IsPortalAdmin, IsUnderUsageLimit

from .models import Projeto
from .serializers import ProjetoSerializer
from .use_cases import create_projeto, delete_projeto, update_projeto


class ProjetoViewSet(viewsets.ModelViewSet):
    queryset = Projeto.objects.all()  # ty: ignore[missing-attribute]
    serializer_class = ProjetoSerializer
    lookup_field = 'slug'

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAuthenticated, IsPortalAdmin, IsUnderUsageLimit]
        else:
            permission_classes = [permissions.AllowAny]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        create_projeto(serializer)

    def perform_update(self, serializer):
        update_projeto(serializer)

    def perform_destroy(self, instance):
        delete_projeto(instance)
