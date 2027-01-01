from django.contrib import admin

from .models import Video


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'plataforma', 'formato', 'papel', 'data_aparicao', 'destaque')
    list_filter = ('plataforma', 'formato', 'destaque', 'data_aparicao')
    search_fields = ('titulo', 'descricao', 'canal_veiculo', 'papel')
    prepopulated_fields = {'slug': ('titulo',)}
    readonly_fields = ('created_at', 'updated_at')
