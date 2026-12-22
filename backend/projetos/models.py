from django.db import models

from config.image_utils import convert_image_field_to_webp
from config.slug_utils import generate_unique_slug


class Projeto(models.Model):
    TIPO_CHOICES = [
        ('academico', 'Acadêmico'),
        ('pessoal', 'Pessoal'),
    ]

    titulo = models.CharField(max_length=200, verbose_name="Título")
    subtitulo = models.CharField(max_length=255, verbose_name="Subtítulo", blank=True, null=True)
    descricao = models.TextField(verbose_name="Descrição (Resumo para o card)")
    conteudo = models.TextField(verbose_name="Conteúdo Completo", blank=True, null=True)
    data_realizacao = models.DateField(verbose_name="Data de Realização")
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, verbose_name="Tipo de Projeto")
    link_externo = models.URLField(verbose_name="Link do Projeto", blank=True, null=True)
    imagem = models.ImageField(upload_to="projetos/", verbose_name="Imagem", blank=True, null=True)
    slug = models.SlugField(max_length=255, unique=True, verbose_name="URL Amigável", blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(Projeto, self.titulo, pk=self.pk)  # ty: ignore[invalid-assignment]
        convert_image_field_to_webp(self.imagem)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Projeto"
        verbose_name_plural = "Projetos"
        ordering = ["-data_realizacao"]
        indexes = [
            models.Index(fields=["-data_realizacao"], name="projetos_data_real_idx"),
            models.Index(fields=["tipo"], name="projetos_tipo_idx"),
        ]
