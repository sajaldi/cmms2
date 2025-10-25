from rest_framework import serializers
from .models import TipoDocumento, EstadoDocumento, Documento, VersionDocumento

class TipoDocumentoSerializer(serializers.ModelSerializer):
    """
    Serializer for the `TipoDocumento` model.

    Provides a standard representation of a `TipoDocumento` instance,
    including its ID, name, and description.
    """
    class Meta:
        model = TipoDocumento
        fields = ['id', 'nombre', 'descripcion']

class EstadoDocumentoSerializer(serializers.ModelSerializer):
    """
    Serializer for the `EstadoDocumento` model.

    Provides a standard representation of an `EstadoDocumento` instance,
    including its ID, name, and description.
    """
    class Meta:
        model = EstadoDocumento
        fields = ['id', 'nombre', 'descripcion']

class VersionDocumentoSerializer(serializers.ModelSerializer):
    """
    Serializer for the `VersionDocumento` model.

    Includes a method field to generate a full URL for the associated file.
    This serializer is used for both standalone `VersionDocumento` instances
    and for nested representations within the `DocumentoSerializer`.
    """
    archivo_url = serializers.SerializerMethodField()

    class Meta:
        model = VersionDocumento
        fields = [
            'id', 'documento', 'archivo', 'archivo_url', 'numero_version',
            'comentarios_version', 'es_version_actual', 'usuario_version',
            'creado_en'
        ]

    def get_archivo_url(self, obj):
        """
        Generates the absolute URL for the `archivo` field.

        Args:
            obj: The `VersionDocumento` instance being serialized.

        Returns:
            A string containing the absolute URL of the file, or None if
            no file is associated or the request context is unavailable.
        """
        if obj.archivo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.archivo.url)
        return None

class DocumentoSerializer(serializers.ModelSerializer):
    """
    Serializer for the `Documento` model.

    Provides a comprehensive representation of a `Documento` instance,
    including details of its current version and read-only fields for
    related model names.
    """
    version_actual = serializers.SerializerMethodField()
    tipo_documento_nombre = serializers.CharField(source='tipo_documento.nombre', read_only=True)
    estado_documento_nombre = serializers.CharField(source='estado_documento.nombre', read_only=True)
    responsable_carga_nombre = serializers.CharField(source='responsable_carga.get_full_name', read_only=True)

    class Meta:
        model = Documento
        fields = [
            'id', 'codigo_documento', 'nombre', 'descripcion',
            'tipo_documento', 'tipo_documento_nombre',
            'estado_documento', 'estado_documento_nombre',
            'fecha_emision', 'fecha_vencimiento',
            'activo_asociado', 'ubicacion_asociada', 'ot_asociada',
            'responsable_carga', 'responsable_carga_nombre',
            'creado_en', 'actualizado_en', 'version_actual'
        ]

    def get_version_actual(self, obj):
        """
        Retrieves and serializes the current version of the document.

        Args:
            obj: The `Documento` instance being serialized.

        Returns:
            A dictionary representing the serialized current version,
            or None if no current version exists.
        """
        version_actual = obj.get_version_actual()
        if version_actual:
            return VersionDocumentoSerializer(version_actual, context=self.context).data
        return None
