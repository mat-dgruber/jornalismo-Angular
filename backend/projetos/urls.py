from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ProjetoViewSet

router = DefaultRouter()
router.register(r'', ProjetoViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
