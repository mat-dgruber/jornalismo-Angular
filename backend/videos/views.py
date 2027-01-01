from dataclasses import asdict

from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle

from config.permissions import IsPortalAdmin, IsUnderUsageLimit

from .metadata_extractor import preview_video_metadata
from .models import Video
from .serializers import VideoPreviewRequestSerializer, VideoSerializer
from .use_cases import create_video, delete_video, update_video


class VideoPreviewThrottle(UserRateThrottle):
    rate = '15/min'


class VideoViewSet(viewsets.ModelViewSet):
    queryset = Video.objects.all()  # ty: ignore[missing-attribute]
    serializer_class = VideoSerializer
    lookup_field = 'slug'

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAuthenticated, IsPortalAdmin, IsUnderUsageLimit]
        elif self.action == 'preview_metadata':
            permission_classes = [permissions.IsAuthenticated, IsPortalAdmin]
        else:
            permission_classes = [permissions.AllowAny]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params

        plataforma = (params.get('plataforma') or '').strip().lower()
        if plataforma in ('youtube', 'instagram'):
            queryset = queryset.filter(plataforma=plataforma)

        papel = (params.get('papel') or '').strip()
        if papel:
            queryset = queryset.filter(papel__iexact=papel)

        destaque = (params.get('destaque') or '').strip().lower()
        if destaque == 'true':
            queryset = queryset.filter(destaque=True)

        priorizar_destaque = (params.get('priorizar_destaque') or '').strip().lower()
        if priorizar_destaque == 'true':
            queryset = queryset.order_by('-destaque', '-data_aparicao', '-created_at')
        else:
            queryset = queryset.order_by('-data_aparicao', '-created_at')

        limit_raw = (params.get('limit') or '').strip()
        if limit_raw.isdigit():
            limit = max(1, min(int(limit_raw), 100))
            queryset = queryset[:limit]

        return queryset

    def perform_create(self, serializer):
        create_video(serializer)

    def perform_update(self, serializer):
        update_video(serializer)

    def perform_destroy(self, instance):
        delete_video(instance)

    @action(
        detail=False,
        methods=['post'],
        url_path='preview-metadata',
        throttle_classes=[VideoPreviewThrottle],
    )
    def preview_metadata(self, request):
        req_serializer = VideoPreviewRequestSerializer(data=request.data)
        req_serializer.is_valid(raise_exception=True)

        try:
            preview = preview_video_metadata(req_serializer.validated_data['url'])
        except ValueError as exc:
            return Response({'url': [str(exc)]}, status=status.HTTP_400_BAD_REQUEST)

        return Response(asdict(preview), status=status.HTTP_200_OK)
