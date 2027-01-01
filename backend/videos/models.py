from django.db import models

from config.image_utils import convert_image_field_to_webp
from config.slug_utils import generate_unique_slug


class Video(models.Model):
    PLATAFORMA_CHOICES = [
        ('youtube', 'YouTube'),
        ('instagram', 'Instagram'),
    ]

    FORMATO_CHOICES = [
        ('horizontal', 'Horizontal (16:9)'),
        ('vertical', 'Vertical (9:16)'),
    ]

    titulo = models.CharField(max_length=200, verbose_name="Título")
    descricao = models.TextField(blank=True, default="", verbose_name="Descrição")
    url_video = models.URLField(max_length=500, unique=True, verbose_name="URL do Vídeo")
    plataforma = models.CharField(max_length=20, choices=PLATAFORMA_CHOICES, verbose_name="Plataforma")
    formato = models.CharField(
        max_length=20,
        choices=FORMATO_CHOICES,
        default='horizontal',
        verbose_name="Formato",
    )
    thumbnail_url = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="URL da Thumbnail Externa",
    )
    imagem = models.ImageField(
        upload_to="videos/",
        blank=True,
        null=True,
        verbose_name="Capa (WebP)",
    )
    canal_veiculo = models.CharField(max_length=120, blank=True, verbose_name="Canal / Veículo")
    papel = models.CharField(max_length=80, blank=True, verbose_name="Papel / Participação")
    data_aparicao = models.DateField(verbose_name="Data da Aparição")
    destaque = models.BooleanField(default=False, verbose_name="Destaque na Home")
    slug = models.SlugField(max_length=255, unique=True, blank=True, verbose_name="URL Amigável")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(Video, self.titulo, pk=self.pk)  # ty: ignore[invalid-assignment]
        if self.plataforma == 'instagram':
            # Never persist expiring Instagram CDN URLs as permanent thumbnails.
            self.thumbnail_url = None  # ty: ignore[invalid-assignment]
        convert_image_field_to_webp(self.imagem)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Vídeo"
        verbose_name_plural = "Vídeos"
        ordering = ["-data_aparicao", "-created_at"]
        indexes = [
            models.Index(fields=["-data_aparicao", "-created_at"], name="videos_data_created_idx"),
            models.Index(fields=["plataforma"], name="videos_plataforma_idx"),
            models.Index(fields=["destaque", "-data_aparicao"], name="videos_destaque_data_idx"),
            models.Index(fields=["papel"], name="videos_papel_idx"),
        ]
