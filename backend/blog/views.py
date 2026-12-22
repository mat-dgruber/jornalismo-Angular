# MARK: - Imports & Dependencies
from django.contrib.auth.models import User
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from config.permissions import IsPortalAdmin, IsUnderUsageLimit

from .models import Post
from .serializers import PostSerializer, UserSerializer
from .use_cases import create_post, delete_post, update_post


# MARK: - ViewSets
class PostViewSet(viewsets.ModelViewSet):
    """ViewSet para operações de CRUD em artigos e postagens do Blog.

    Permite visualização pública dos posts e exige autenticação Firebase
    para mutações de conteúdo (criação, edição e exclusão) e listagem de autores.
    """

    # MARK: - Configuration & Querysets
    queryset = Post.objects.select_related('author').all()  # ty: ignore[missing-attribute]
    serializer_class = PostSerializer
    lookup_field = 'slug'

    # MARK: - Permission Strategy
    def get_permissions(self):
        """Define dinamicamente a política de permissões por ação do ViewSet.

        Returns:
            list[permissions.BasePermission]: Lista de instâncias de classes de permissão
            aplicáveis para a requisição corrente.
        """
        # Mutações e listagem interna de usuários exigem autenticação do autor
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'users']:
            permission_classes = [permissions.IsAuthenticated, IsPortalAdmin, IsUnderUsageLimit]
        else:
            # Leituras (list, retrieve) são abertas publicamente para o portal
            permission_classes = [permissions.AllowAny]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        create_post(serializer)

    def perform_update(self, serializer):
        update_post(serializer)

    def perform_destroy(self, instance):
        delete_post(instance)

    # MARK: - Custom Actions
    @action(
        detail=False,
        methods=['get'],
        permission_classes=[permissions.IsAuthenticated, IsPortalAdmin],
    )
    def users(self, request):
        """Retorna a listagem de autores cadastrados no sistema.

        Args:
            request (rest_framework.request.Request): Requisição HTTP contendo credenciais válidas.

        Returns:
            rest_framework.response.Response: Resposta JSON contendo IDs e nomes dos autores.
        """
        users = User.objects.all()
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)
