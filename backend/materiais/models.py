from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse

from config.image_utils import convert_image_field_to_webp
from config.slug_utils import generate_unique_slug

ALLOWED_MATERIAL_EXTENSIONS = [
    "pdf",
    "doc",
    "docx",
    "epub",
    "ppt",
    "pptx",
    "txt",
    "md",
    "zip",
    "png",
    "jpg",
    "jpeg",
    "webp",
]


# Create your models here.
class Material(models.Model):
    name = models.CharField(max_length=200, verbose_name="Nome")
    description = models.TextField(verbose_name="Descrição")
    file = models.FileField(
        upload_to="materiais",
        verbose_name="Arquivo",
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=ALLOWED_MATERIAL_EXTENSIONS)],
    )
    image = models.ImageField(upload_to="materiais", verbose_name="Imagem")
    category = models.CharField(max_length=50, verbose_name="Categoria")
    slug = models.SlugField(unique=True, verbose_name="URL Amigável (ex: sobre-nos)", blank=True)
    type = models.CharField(max_length=50, verbose_name="Tipo (pago ou gratuito)", choices=[('gratuito', 'Gratuito'), ('pago', 'Pago')], default='gratuito')
    external_link = models.URLField(verbose_name="Link Externo (Para materiais pagos)", blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Preço", blank=True, null=True)
    published_date = models.DateTimeField(auto_now_add=True, verbose_name="Data de Publicação")
    updated_date = models.DateTimeField(auto_now=True, verbose_name="Data de Atualização")
    
    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(Material, self.name, pk=self.pk)  # ty: ignore[invalid-assignment]
        convert_image_field_to_webp(self.image)
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse("material-detail", kwargs={"slug": self.slug})

    class Meta:
        verbose_name = "Material"
        verbose_name_plural = "Materiais"
        ordering = ["-published_date"]
        indexes = [
            models.Index(fields=["category"], name="materiais_category_idx"),
        ]