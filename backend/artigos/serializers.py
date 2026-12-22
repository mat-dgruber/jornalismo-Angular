from rest_framework import serializers

from config.sanitization import sanitize_rich_html

from .models import Artigo


class ArtigoSerializer(serializers.ModelSerializer):
    def validate_conteudo(self, value: str) -> str:
        return sanitize_rich_html(value)

    class Meta:
        model = Artigo
        fields = '__all__'
        read_only_fields = ['slug', 'created_at', 'updated_at']
