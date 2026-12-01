from django.contrib import admin
from django.db import connections
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import path, include, re_path

from django.conf import settings
from django.conf.urls.static import static


def livez(request):
    return JsonResponse({"status": "ok"})


def readyz(request):
    try:
        connections["default"].ensure_connection()
    except Exception:
        return JsonResponse({"status": "not_ready"}, status=503)
    return JsonResponse({"status": "ok"})


def scalar_docs(request):
    return render(request, "scalar.html")


urlpatterns = [
    path('livez', livez, name='livez'),
    path('readyz', readyz, name='readyz'),
    # Referência interativa servida na URL canônica /scalar (fora do schema da API).
    re_path(r'^scalar$', scalar_docs, name='scalar'),
    path('admin/', admin.site.urls),
    path('api/blog/', include('blog.urls')),
    path('api/', include('materiais.urls')),
    path('api/artigos/', include('artigos.urls')),
    path('api/projetos/', include('projetos.urls')),
    path('api/admin/usage/', include('config.api_urls')), # New endpoint for stats
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
