from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from .models import (
    TipoDocumento, EstadoDocumento, Documento, VersionDocumento,
    Disciplina, Subdisciplina
)

@admin.register(Disciplina)
class DisciplinaAdmin(ImportExportModelAdmin):
    """
    Admin interface for the `Disciplina` model.

    Provides import/export functionality and search capabilities for
    disciplines.
    """
    list_display = ['nombre', 'descripcion']
    search_fields = ['nombre', 'descripcion']

@admin.register(Subdisciplina)
class SubdisciplinaAdmin(ImportExportModelAdmin):
    """
    Admin interface for the `Subdisciplina` model.

    Includes filtering by discipline and autocomplete fields for easier
    management of sub-disciplines.
    """
    list_display = ['nombre', 'disciplina', 'descripcion']
    list_filter = ['disciplina']
    search_fields = ['nombre', 'descripcion', 'disciplina__nombre']
    autocomplete_fields = ['disciplina']

@admin.register(TipoDocumento)
class TipoDocumentoAdmin(ImportExportModelAdmin):
    """
    Admin interface for the `TipoDocumento` model.
    """
    list_display = ['nombre', 'descripcion']
    search_fields = ['nombre', 'descripcion']

@admin.register(EstadoDocumento)
class EstadoDocumentoAdmin(ImportExportModelAdmin):
    """
    Admin interface for the `EstadoDocumento` model.
    """
    list_display = ['nombre', 'descripcion']
    search_fields = ['nombre', 'descripcion']

class VersionDocumentoInline(admin.TabularInline):
    """
    Inline admin interface for `VersionDocumento`.

    Allows for the management of document versions directly within the
    `Documento` admin page.
    """
    model = VersionDocumento
    extra = 1
    fields = ['archivo', 'numero_version', 'comentarios_version', 'es_version_actual', 'usuario_version']

@admin.register(Documento)
class DocumentoAdmin(ImportExportModelAdmin):
    """
    Admin interface for the `Documento` model.

    Provides a comprehensive interface with filtering, searching, and
    in-line editing of document versions.
    """
    list_display = ['codigo_documento', 'nombre', 'tipo_documento', 'estado_documento', 
                   'disciplina', 'subdisciplina', 'fecha_emision', 'fecha_vencimiento', 
                   'responsable_carga']
    list_filter = ['tipo_documento', 'estado_documento', 'disciplina', 'subdisciplina',
                  'fecha_emision', 'fecha_vencimiento']
    search_fields = ['codigo_documento', 'nombre', 'descripcion']
    date_hierarchy = 'fecha_emision'
    inlines = [VersionDocumentoInline]
    readonly_fields = ['creado_en', 'actualizado_en']
    autocomplete_fields = ['activo_asociado', 'ubicacion_asociada', 'ot_asociada', 'responsable_carga']

    fieldsets = (
        ('Información General', {
            'fields': ('codigo_documento', 'nombre', 'descripcion', 
                      'tipo_documento', 'estado_documento')
        }),
        ('Clasificación Técnica', {
            'fields': ('disciplina', 'subdisciplina')
        }),
        ('Fechas', {
            'fields': ('fecha_emision', 'fecha_vencimiento')
        }),
        ('Relaciones', {
            'fields': ('activo_asociado', 'ubicacion_asociada', 'ot_asociada')
        }),
        ('Auditoría', {
            'fields': ('responsable_carga', 'creado_en', 'actualizado_en'),
            'classes': ('collapse',)
        }),
    )

@admin.register(VersionDocumento)
class VersionDocumentoAdmin(ImportExportModelAdmin):
    """
    Admin interface for the `VersionDocumento` model.
    """
    list_display = ['documento', 'numero_version', 'es_version_actual', 'usuario_version', 'creado_en']
    list_filter = ['es_version_actual', 'creado_en']
    search_fields = ['documento__nombre', 'documento__codigo_documento', 'comentarios_version']
    readonly_fields = ['creado_en']
    autocomplete_fields = ['documento', 'usuario_version']
