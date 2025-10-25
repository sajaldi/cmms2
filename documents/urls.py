"""
URL patterns for the `documents` app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'tipos-documento', views.TipoDocumentoViewSet)
router.register(r'estados-documento', views.EstadoDocumentoViewSet)
router.register(r'documentos', views.DocumentoViewSet)
router.register(r'versiones-documento', views.VersionDocumentoViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
