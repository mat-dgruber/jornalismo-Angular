from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.db import connections
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import include, path, re_path
from drf_spectacular.views import SpectacularAPIView

from .views import AuthMeView


def livez(request):
    return JsonResponse({"status": "ok"})


def readyz(request):
    try:
        conn = connections["default"]
        conn.ensure_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        return JsonResponse({"status": "not_ready"}, status=503)
    return JsonResponse({"status": "ok"})


def scalar_docs(request):
    return render(request, "scalar.html")


urlpatterns = [
    path('livez', livez, name='livez'),
    path('readyz', readyz, name='readyz'),
    # Referência interativa servida na URL canônica /scalar (fora do schema da API).
    re_path(r'^scalar/?$', scalar_docs, name='scalar'),
    path('openapi.json', SpectacularAPIView.as_view(), {'format': 'json'}, name='openapi'),
    path('admin/', admin.site.urls),
    path('api/auth/me/', AuthMeView.as_view(), name='auth-me'),
    path('api/blog/', include('blog.urls')),
    path('api/', include('materiais.urls')),
    path('api/artigos/', include('artigos.urls')),
    path('api/projetos/', include('projetos.urls')),
    path('api/videos/', include('videos.urls')),
    path('api/admin/usage/', include('config.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
