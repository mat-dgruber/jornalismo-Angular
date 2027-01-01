from rest_framework import serializers

from .models import Video
from .url_utils import normalize_video_url


class VideoSerializer(serializers.ModelSerializer):
    capa_url = serializers.SerializerMethodField()
    remover_imagem = serializers.BooleanField(write_only=True, required=False, default=False)
    aviso_capa = serializers.CharField(read_only=True, required=False, allow_null=True)

    class Meta:
        model = Video
        fields = [
            'id',
            'titulo',
            'descricao',
            'url_video',
            'plataforma',
            'formato',
            'thumbnail_url',
            'imagem',
            'capa_url',
            'canal_veiculo',
            'papel',
            'data_aparicao',
            'destaque',
            'slug',
            'created_at',
            'updated_at',
            'remover_imagem',
            'aviso_capa',
        ]
        read_only_fields = ['slug', 'created_at', 'updated_at', 'capa_url', 'aviso_capa']
        extra_kwargs = {
            'plataforma': {'required': False},
            'formato': {'required': False},
            'url_video': {'validators': []},
        }

    def get_capa_url(self, obj: Video) -> str | None:
        if obj.imagem:
            try:
                url = obj.imagem.url  # ty: ignore[missing-attribute]
                request = self.context.get('request')
                if request and url.startswith('/'):
                    return request.build_absolute_uri(url)
                return url
            except (OSError, ValueError):
                return None
        return str(obj.thumbnail_url) if obj.thumbnail_url else None

    def validate_url_video(self, value: str) -> str:
        try:
            normalized = normalize_video_url(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from exc

        qs = Video.objects.filter(url_video=normalized.url_normalizada)  # ty: ignore[missing-attribute]
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Este vídeo já está cadastrado.")

        self._normalized_video = normalized
        return normalized.url_normalizada

    def validate(self, attrs):
        normalized = getattr(self, '_normalized_video', None)
        if normalized is not None:
            attrs['plataforma'] = normalized.plataforma
            if not attrs.get('formato'):
                attrs['formato'] = normalized.formato
            if normalized.plataforma == 'instagram':
                attrs['thumbnail_url'] = None
        elif self.instance is not None and self.instance.plataforma == 'instagram':
            attrs['thumbnail_url'] = None
        return attrs

    def to_representation(self, instance):
        data = super().to_representation(instance)
        aviso = getattr(instance, '_aviso_capa', None)
        if aviso:
            data['aviso_capa'] = aviso
        return data


class VideoPreviewRequestSerializer(serializers.Serializer):
    url = serializers.URLField(max_length=500)
