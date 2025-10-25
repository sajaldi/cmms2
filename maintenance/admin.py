# maintenance/admin.py
"""
Admin interface for the `maintenance` app.
"""
from django.contrib import admin
from django.urls import path, reverse
from django.shortcuts import render
from django.utils import timezone
from django.utils.html import format_html
from datetime import date
from dateutil.relativedelta import relativedelta

from .models import OrdenTrabajo, PlanMantenimientoPreventivo, TareaMantenimientoPreventivo, Especialidad, ManoDeObraPlan
from assets.models import Activo

class ManoDeObraPlanInline(admin.TabularInline):
    """
    Inline admin interface for `ManoDeObraPlan`.

    Allows for the management of labor requirements directly within the
    `PlanMantenimientoPreventivo` admin page.
    """
    model = ManoDeObraPlan
    extra = 1
    verbose_name = "Personal Requerido"
    verbose_name_plural = "Personal y Horas-Hombre Estimadas"
    raw_id_fields = ('especialidad',)

@admin.register(Especialidad)
class EspecialidadAdmin(admin.ModelAdmin):
    """
    Admin interface for the `Especialidad` model.
    """
    search_fields = ('nombre',)
    

@admin.register(OrdenTrabajo)
class OrdenTrabajoAdmin(admin.ModelAdmin):
    """
    Admin interface for the `OrdenTrabajo` model.
    """
    list_display = ('id', 'activo', 'tipo_mantenimiento', 'estado', 'prioridad', 'asignado_a', 'horas_hombre_reales', 'fecha_solicitud')
    fieldsets = (
        ('Información General', {'fields': ('activo', 'tipo_mantenimiento', 'estado', 'prioridad', 'plan_mp_origen')}),
        ('Descripción', {'fields': ('descripcion_problema', 'notas_resolucion')}),
        ('Asignación y Cierre', {'fields': ('solicitado_por', 'asignado_a', 'fecha_cierre', 'horas_hombre_reales')}),
    )
    readonly_fields = ('fecha_solicitud', 'solicitado_por', 'plan_mp_origen')
    list_filter = ('estado', 'prioridad', 'tipo_mantenimiento', 'asignado_a', 'activo__ubicacion')
    search_fields = ('id', 'activo__codigo_inventario_iop', 'activo__descripcion', 'descripcion_problema')
    list_per_page = 25
    raw_id_fields = ('activo', 'solicitado_por', 'asignado_a', 'plan_mp_origen')

@admin.register(TareaMantenimientoPreventivo)
class TareaMantenimientoPreventivoAdmin(admin.ModelAdmin):
    """
    Admin interface for the `TareaMantenimientoPreventivo` model.
    """
    list_display = ('activo', 'plan_mp', 'proxima_ejecucion', 'ultima_ejecucion')
    list_filter = ('proxima_ejecucion',)
    search_fields = ('activo__codigo_inventario_iop', 'plan_mp__nombre_plan')
    raw_id_fields = ('activo', 'plan_mp')

@admin.register(PlanMantenimientoPreventivo)
class PlanMantenimientoPreventivoAdmin(admin.ModelAdmin):
    """
    Admin interface for the `PlanMantenimientoPreventivo` model.

    Includes a custom calendar view for visualizing maintenance schedules.
    """
    inlines = [ManoDeObraPlanInline]
    
    list_display = ('nombre_plan', 'get_asociacion', 'frecuencia_valor', 'frecuencia_unidad', 'is_active', 'total_horas_hombre')
    list_filter = ('is_active', 'frecuencia_unidad', 'tipo_activo_asociado', 'modelo_asociado')
    search_fields = ('nombre_plan',)
    raw_id_fields = ('activo_especifico', 'modelo_asociado', 'tipo_activo_asociado')
    
    change_list_template = "admin/maintenance/planmantenimientopreventivo/change_list.html"
    
    fieldsets = (
        (None, {'fields': ('nombre_plan', 'descripcion_tareas', 'is_active')}),
        ('Asociación (Elegir solo una)', {'fields': ('activo_especifico', 'modelo_asociado', 'tipo_activo_asociado')}),
        ('Frecuencia', {'fields': (('frecuencia_valor', 'frecuencia_unidad'), 'fecha_inicio_plan')}),
    )

    def get_asociacion(self, obj):
        """
        Returns a string describing the asset association of the plan.

        Args:
            obj: The `PlanMantenimientoPreventivo` instance.

        Returns:
            A string indicating whether the plan is applied to a specific
            asset, a model, or a type of asset.
        """
        if obj.activo_especifico:
            return f"Activo: {obj.activo_especifico.codigo_inventario_iop}"
        if obj.modelo_asociado:
            return f"Modelo: {obj.modelo_asociado}"
        if obj.tipo_activo_asociado:
            return f"Tipo de Activo: {obj.tipo_activo_asociado}"
        return "N/A"
    get_asociacion.short_description = "Aplicado A"

    def total_horas_hombre(self, obj):
        """
        Calculates the total estimated man-hours for the plan.

        Args:
            obj: The `PlanMantenimientoPreventivo` instance.

        Returns:
            A string with the total estimated hours, or '---' if none.
        """
        total = sum(item.horas_hombre_estimadas for item in obj.mano_de_obra_requerida.all())
        return f"{total} HH" if total > 0 else "---"
    total_horas_hombre.short_description = 'HH Estimadas'
    
    def get_urls(self):
        """
        Adds the custom calendar view URL to the admin URLs.
        """
        urls = super().get_urls()
        custom_urls = [
            path('calendario/', self.admin_site.admin_view(self.calendario_view), name='maintenance_calendario_mp'),
        ]
        return custom_urls + urls

    def calendario_view(self, request):
        """
        Renders the calendar view for preventive maintenance plans.

        Args:
            request: The HTTP request.

        Returns:
            An HTTP response with the rendered calendar template.
        """
        year = int(request.GET.get('year', timezone.now().year))
        eventos = self.calcular_eventos_anuales(year)
        context = dict(
           self.admin_site.each_context(request),
           title=f"Calendario de Mantenimiento Preventivo {year}",
           eventos=eventos,
           selected_year=year,
           available_years=range(timezone.now().year - 2, timezone.now().year + 3)
        )
        return render(request, 'admin/maintenance/calendario_mp.html', context)

    def calcular_eventos_anuales(self, year):
        """
        Calculates the scheduled maintenance events for a given year.

        Args:
            year: The year for which to calculate events.

        Returns:
            A dictionary with months as keys and a list of event
            dictionaries as values.
        """
        eventos_por_mes = {i: [] for i in range(1, 13)}
        planes = PlanMantenimientoPreventivo.objects.filter(is_active=True)

        for plan in planes:
            activos_del_plan = Activo.objects.none()
            if plan.activo_especifico:
                activos_del_plan = Activo.objects.filter(pk=plan.activo_especifico.pk)
            elif plan.modelo_asociado:
                activos_del_plan = Activo.objects.filter(modelo=plan.modelo_asociado)
            elif plan.tipo_activo_asociado:
                activos_del_plan = Activo.objects.filter(tipo_activo__in=plan.tipo_activo_asociado.get_descendants(include_self=True))
            
            hh_estimadas = sum(item.horas_hombre_estimadas for item in plan.mano_de_obra_requerida.all())

            for activo in activos_del_plan:
                fecha_actual = plan.fecha_inicio_plan
                delta = None
                if plan.frecuencia_unidad == 'DIAS': delta = relativedelta(days=plan.frecuencia_valor)
                elif plan.frecuencia_unidad == 'SEMANAS': delta = relativedelta(weeks=plan.frecuencia_valor)
                elif plan.frecuencia_unidad == 'MESES': delta = relativedelta(months=plan.frecuencia_valor)
                elif plan.frecuencia_unidad == 'ANOS': delta = relativedelta(years=plan.frecuencia_valor)
                
                if not delta: continue

                while fecha_actual.year <= year:
                    if fecha_actual.year == year:
                        eventos_por_mes[fecha_actual.month].append({
                            'dia': fecha_actual.day,
                            'plan': plan.nombre_plan,
                            'activo': activo.codigo_inventario_iop,
                            'hh': hh_estimadas,
                        })
                    if plan.frecuencia_valor > 0:
                        fecha_actual += delta
                    else:
                        break

        for mes in eventos_por_mes:
            eventos_por_mes[mes].sort(key=lambda x: x['dia'])

        return eventos_por_mes
