from rest_framework import serializers
from .models import TipoDocumento, EstadoDocumento, Documento, VersionDocumento

class TipoDocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoDocumento
        fields = ['id', 'nombre', 'descripcion']

class EstadoDocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = EstadoDocumento
        fields = ['id', 'nombre', 'descripcion']

class VersionDocumentoSerializer(serializers.ModelSerializer):
    archivo_url = serializers.SerializerMethodField()

    class Meta:
        model = VersionDocumento
        fields = [
            'id', 'documento', 'archivo', 'archivo_url', 'numero_version',
            'comentarios_version', 'es_version_actual', 'usuario_version',
            'creado_en'
        ]

    def get_archivo_url(self, obj):
        if obj.archivo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.archivo.url)
        return None

class DocumentoSerializer(serializers.ModelSerializer):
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
        version_actual = obj.get_version_actual()
        if version_actual:
            return VersionDocumentoSerializer(version_actual, context=self.context).data
        return None