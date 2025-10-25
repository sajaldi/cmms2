# assets/admin.py
"""
Admin interface for the `assets` app.
"""
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from mptt.admin import DraggableMPTTAdmin
from import_export.admin import ImportExportModelAdmin

from .models import Institucion, Ubicacion, TipoActivo, EstadoActivo, Activo, HistorialCambioActivo, Marca, Modelo
from .resources import ActivoResource, MarcaResource, ModeloResource, TipoActivoResource

class ActivoInline(admin.TabularInline):
    """
    Inline admin interface for `Activo`.

    Displays a read-only list of assets associated with a `Modelo`.
    """
    model = Activo
    
    fields = ('ver_activo', 'codigo_inventario_iop', 'descripcion', 'ubicacion', 'estado')
    readonly_fields = ('ver_activo', 'codigo_inventario_iop', 'descripcion', 'ubicacion', 'estado')
    raw_id_fields = ('ubicacion',)
    extra = 0
    can_delete = False
    verbose_name = "Activo Asociado"
    verbose_name_plural = "Activos Asociados a este Modelo"

    def ver_activo(self, obj):
        """
        Returns an HTML link to the admin change page for the asset.

        Args:
            obj: The `Activo` instance.

        Returns:
            An HTML string with a link to the asset's admin page.
        """
        url = reverse('admin:assets_activo_change', args=[obj.pk])
        return format_html('<a href="{}">Ver/Editar</a>', url)
    
    ver_activo.short_description = 'Acción'

@admin.register(Marca)
class MarcaAdmin(ImportExportModelAdmin):
    """
    Admin interface for the `Marca` model.
    """
    resource_class = MarcaResource
    search_fields = ('nombre',)

@admin.register(Modelo)
class ModeloAdmin(ImportExportModelAdmin):
    """
    Admin interface for the `Modelo` model.

    Includes an inline view of associated assets.
    """
    resource_class = ModeloResource
    list_display = ('nombre', 'marca', 'tipo_activo', 'especificaciones')
    list_filter = ('marca', 'tipo_activo')
    search_fields = ('nombre', 'marca__nombre', 'tipo_activo__nombre')
    inlines = [ActivoInline]

@admin.register(Institucion)
class InstitucionAdmin(admin.ModelAdmin):
    """
    Admin interface for the `Institucion` model.
    """
    search_fields = ('nombre', 'acronimo')

@admin.register(Ubicacion)
class UbicacionAdmin(DraggableMPTTAdmin):
    """
    Admin interface for the `Ubicacion` model.

    Uses a draggable interface for managing the location hierarchy.
    """
    list_display = ('tree_actions', 'indented_title',)
    list_display_links = ('indented_title',)
    search_fields = ('nombre',)

@admin.register(TipoActivo)
class TipoActivoAdmin(ImportExportModelAdmin, DraggableMPTTAdmin):
    """
    Admin interface for the `TipoActivo` model.

    Combines import/export functionality with a draggable interface for
    managing the asset type hierarchy.
    """
    resource_class = TipoActivoResource
    list_display = ('tree_actions', 'indented_title', 'codigo_universal')
    list_display_links = ('indented_title',)
    search_fields = ('nombre', 'codigo_universal')

@admin.register(EstadoActivo)
class EstadoActivoAdmin(admin.ModelAdmin):
    """
    Admin interface for the `EstadoActivo` model.
    """
    search_fields = ('nombre',)

@admin.register(Activo)
class ActivoAdmin(ImportExportModelAdmin):
    """
    Admin interface for the `Activo` model.

    Provides a detailed view of assets, including custom display fields
    for hierarchical data.
    """
    resource_class = ActivoResource
    list_display = ('codigo_inventario_iop','codigo','descripcion', 'tipo_activo', 'marca', 'modelo', 'full_ubicacion_path', 'estado')
    list_filter = ('estado', 'tipo_activo', 'marca', 'ubicacion')
    search_fields = ('codigo_inventario_iop', 'descripcion', 'numero_serie', 'marca__nombre', 'modelo__nombre')
    list_per_page = 25
    raw_id_fields = ('ubicacion', 'tipo_activo', 'marca', 'modelo', 'institucion')
    fieldsets = (
        (None, {'fields': ('codigo_inventario_iop', 'codigo','descripcion')}),
        ('Clasificación', {'classes': ('two-columns',), 'fields': (('tipo_activo', 'display_full_tipo_activo_path'), ('marca', 'modelo'), ('numero_serie',),)}),
        ('Asignación y Estado', {'classes': ('two-columns',), 'fields': (('ubicacion', 'display_full_ubicacion_path'), ('institucion',), ('estado',),)}),
        ('Contexto de Ubicación', {'fields': ('display_location_context',),}),
        ('Datos de Adquisición', {'fields': ('fecha_adquisicion', 'fecha_puesta_en_marcha', 'costo_adquisicion')}),
    )
    readonly_fields = ('display_full_ubicacion_path', 'display_location_context', 'display_full_tipo_activo_path')

    def display_full_tipo_activo_path(self, obj):
        """
        Displays the full hierarchical path of the asset type.

        Args:
            obj: The `Activo` instance.

        Returns:
            A string representing the full path of the asset type.
        """
        if obj.tipo_activo:
            ancestors = obj.tipo_activo.get_ancestors(include_self=True)
            return " > ".join([anc.nombre for anc in ancestors])
        return "Sin tipo asignado"
    display_full_tipo_activo_path.short_description = 'Ruta Completa Tipo'

    def display_full_ubicacion_path(self, obj):
        """
        Displays the full hierarchical path of the asset's location.

        Args:
            obj: The `Activo` instance.

        Returns:
            A string representing the full path of the location.
        """
        if obj.ubicacion:
            ancestors = obj.ubicacion.get_ancestors(include_self=True)
            return " > ".join([anc.nombre for anc in ancestors])
        return "---"
    display_full_ubicacion_path.short_description = 'Ruta Completa'

    def display_location_context(self, obj):
        """
        Displays the asset's location in its hierarchical context.

        Args:
            obj: The `Activo` instance.

        Returns:
            An HTML string with a list-based representation of the
            location context.
        """
        if not obj.ubicacion: return "No se ha asignado una ubicación a este activo."
        parent = obj.ubicacion.padre
        siblings = Activo.objects.filter(ubicacion=obj.ubicacion).exclude(pk=obj.pk)
        html = '<div class="location-context-display"><ul>'
        if parent: html += f'<li><strong>{parent.nombre}</strong><ul>'
        html += f'<li>{obj.ubicacion.nombre}<ul>'
        html += f'<li class="current-asset">⚙️ {obj.codigo_inventario_iop} ({obj.descripcion})</li>'
        for sibling in siblings: html += f'<li>⚙️ {sibling.codigo_inventario_iop} ({sibling.descripcion})</li>'
        html += '</ul></li>'
        if parent: html += '</ul></li>'
        html += '</ul></div>'
        return format_html(html)
    display_location_context.short_description = 'Ubicación en Jerarquía'

    def full_ubicacion_path(self, obj):
        """
        Returns the full hierarchical path of the asset's location.

        Args:
            obj: The `Activo` instance.

        Returns:
            A string representing the full path of the location.
        """
        if obj.ubicacion:
            ancestors = obj.ubicacion.get_ancestors(include_self=True)
            return " > ".join([anc.nombre for anc in ancestors])
        return "---"
    full_ubicacion_path.short_description = 'Ubicación Completa'
    full_ubicacion_path.admin_order_field = 'ubicacion'

    class Media:
        css = {'all': ('admin/css/custom.css',)}

@admin.register(HistorialCambioActivo)
class HistorialCambioActivoAdmin(admin.ModelAdmin):
    """
    Admin interface for the `HistorialCambioActivo` model.

    Provides a read-only view of the change history for assets.
    """
    list_display = ('activo', 'fecha_hora_cambio', 'usuario', 'campo_modificado')
    list_filter = ('usuario', 'campo_modificado', 'fecha_hora_cambio')
    readonly_fields = ('activo', 'fecha_hora_cambio', 'usuario', 'campo_modificado', 'valor_anterior', 'valor_nuevo', 'motivo_justificacion')
    search_fields = ('activo__codigo_inventario_iop',)
