from rest_framework import serializers

from config.sanitization import sanitize_rich_html

from .models import Projeto


class ProjetoSerializer(serializers.ModelSerializer):
    def validate_conteudo(self, value: str | None) -> str:
        return sanitize_rich_html(value)

    class Meta:
        model = Projeto
        fields = '__all__'
        read_only_fields = ['slug', 'created_at', 'updated_at']
