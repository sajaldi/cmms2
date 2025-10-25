from rest_framework import viewsets, filters
from rest_framework.parsers import MultiPartParser, FormParser
from django_filters.rest_framework import DjangoFilterBackend
from .models import TipoDocumento, EstadoDocumento, Documento, VersionDocumento
from .serializers import (
    TipoDocumentoSerializer, EstadoDocumentoSerializer,
    DocumentoSerializer, VersionDocumentoSerializer
)

class TipoDocumentoViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows `TipoDocumento` instances to be viewed or edited.

    Provides standard CRUD operations for the `TipoDocumento` model.
    It supports searching by `nombre` and `descripcion`, and ordering by `nombre`.
    """
    queryset = TipoDocumento.objects.all()
    serializer_class = TipoDocumentoSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre', 'descripcion']
    ordering_fields = ['nombre']
    ordering = ['nombre']

class EstadoDocumentoViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows `EstadoDocumento` instances to be viewed or edited.

    Provides standard CRUD operations for the `EstadoDocumento` model.
    It supports searching by `nombre` and `descripcion`, and ordering by `nombre`.
    """
    queryset = EstadoDocumento.objects.all()
    serializer_class = EstadoDocumentoSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre', 'descripcion']
    ordering_fields = ['nombre']
    ordering = ['nombre']

class DocumentoViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows `Documento` instances to be viewed or edited.

    Provides standard CRUD operations for the `Documento` model.
    It supports filtering on various fields, searching by document code, name,
    and description, and ordering. It also injects the request context into
    the serializer to handle related data.
    """
    queryset = Documento.objects.all()
    serializer_class = DocumentoSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = {
        'tipo_documento': ['exact'],
        'estado_documento': ['exact'],
        'activo_asociado': ['exact'],
        'ubicacion_asociada': ['exact'],
        'ot_asociada': ['exact'],
        'fecha_emision': ['gte', 'lte'],
        'fecha_vencimiento': ['gte', 'lte'],
        'responsable_carga': ['exact']
    }
    search_fields = ['codigo_documento', 'nombre', 'descripcion']
    ordering_fields = ['codigo_documento', 'nombre', 'creado_en', 'actualizado_en']
    ordering = ['-creado_en']

    def get_serializer_context(self):
        """
        Injects the request object into the serializer context.

        This is useful for serializers that need access to the request,
        for example, to build absolute URLs.

        Returns:
            The serializer context dictionary with the request object included.
        """
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class VersionDocumentoViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows `VersionDocumento` instances to be viewed or edited.

    Provides standard CRUD operations for the `VersionDocumento` model.
    It supports file uploads and filtering by document, current version status,
    and user. It also injects the request context into the serializer.
    """
    queryset = VersionDocumento.objects.all()
    serializer_class = VersionDocumentoSerializer
    parser_classes = (MultiPartParser, FormParser)
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = {
        'documento': ['exact'],
        'es_version_actual': ['exact'],
        'usuario_version': ['exact']
    }
    ordering_fields = ['numero_version', 'creado_en']
    ordering = ['-numero_version']

    def get_serializer_context(self):
        """
        Injects the request object into the serializer context.

        This is useful for serializers that need access to the request,
        for example, to build absolute URLs for file fields.

        Returns:
            The serializer context dictionary with the request object included.
        """
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
