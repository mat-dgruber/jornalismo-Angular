from rest_framework import permissions, viewsets

from config.permissions import IsPortalAdmin, IsUnderUsageLimit

from .models import Material
from .serializers import MaterialSerializer
from .use_cases import create_material, delete_material, update_material


class MaterialViewSet(viewsets.ModelViewSet):
    queryset = Material.objects.all()  # ty: ignore[missing-attribute]
    serializer_class = MaterialSerializer
    lookup_field = 'slug'

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAuthenticated, IsPortalAdmin, IsUnderUsageLimit]
        else:
            permission_classes = [permissions.AllowAny]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        create_material(serializer)

    def perform_update(self, serializer):
        update_material(serializer)

    def perform_destroy(self, instance):
        delete_material(instance)
