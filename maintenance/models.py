# maintenance/models.py
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from assets.models import Activo, TipoActivo, Modelo, Ubicacion

# --- NUEVO MODELO: Especialidad ---
class Especialidad(models.Model):
    nombre = models.CharField(max_length=100, unique=True, help_text="Ej: Electricista, Mecánico HVAC, Ayudante General")
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Especialidad de Mano de Obra"
        verbose_name_plural = "Especialidades de Mano de Obra"


# --- El modelo OrdenTrabajo ahora incluye registro de mano de obra real ---
class OrdenTrabajo(models.Model):
    # ... (TIPO_MANTENIMIENTO, ESTADO_OT, PRIORIDAD se mantienen igual)
    TIPO_MANTENIMIENTO = (('PREVENTIVO', 'Preventivo'), ('CORRECTIVO', 'Correctivo'), ('EMERGENCIA', 'Emergencia'), ('PREDICTIVO', 'Predictivo'), ('INSPECCION', 'Inspección'))
    ESTADO_OT = (('ABIERTA', 'Abierta'), ('ASIGNADA', 'Asignada'), ('EN_PROCESO', 'En Proceso'), ('EN_PAUSA', 'En Pausa'), ('RESUELTA', 'Resuelta'), ('CERRADA', 'Cerrada'), ('CANCELADA', 'Cancelada'))
    PRIORIDAD = (('BAJA', 'Baja'), ('MEDIA', 'Media'), ('ALTA', 'Alta'), ('CRITICA', 'Crítica'))

    activo = models.ForeignKey(Activo, on_delete=models.CASCADE, related_name='ordenes_trabajo')
    tipo_mantenimiento = models.CharField(max_length=20, choices=TIPO_MANTENIMIENTO)
    estado = models.CharField(max_length=20, choices=ESTADO_OT, default='ABIERTA')
    prioridad = models.CharField(max_length=20, choices=PRIORIDAD, default='MEDIA')
    descripcion_problema = models.TextField(help_text="Descripción detallada de la falla o tarea a realizar")
    notas_resolucion = models.TextField(blank=True, null=True, help_text="Descripción del trabajo realizado y la solución")
    solicitado_por = models.ForeignKey(User, on_delete=models.PROTECT, related_name='ots_solicitadas', null=True, blank=True)
    asignado_a = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='ots_asignadas', null=True, blank=True)
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    fecha_cierre = models.DateTimeField(null=True, blank=True)
    plan_mp_origen = models.ForeignKey('PlanMantenimientoPreventivo', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Plan de MP de Origen")

    # --- NUEVO CAMPO PARA HORAS-HOMBRE REALES ---
    horas_hombre_reales = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Total de horas-hombre utilizadas para completar la OT")

    def __str__(self):
        return f"OT-{self.pk:05d} - {self.activo.descripcion}"

    class Meta:
        verbose_name = "Orden de Trabajo"
        verbose_name_plural = "Órdenes de Trabajo"


class PlanMantenimientoPreventivo(models.Model):
    # ... (modelo sin cambios)
    FRECUENCIA_UNIDAD = (('DIAS', 'Días'), ('SEMANAS', 'Semanas'), ('MESES', 'Meses'), ('ANOS', 'Años'))
    nombre_plan = models.CharField(max_length=255, unique=True, help_text="Nombre único para la plantilla del plan. Ej: 'Revisión Mensual Bombas de Agua 5HP'")
    descripcion_tareas = models.TextField(help_text="Lista de tareas estándar a realizar en este plan.")
    activo_especifico = models.ForeignKey(Activo, on_delete=models.CASCADE, null=True, blank=True, help_text="OPCIONAL: Aplicar este plan a UN SOLO activo específico.")
    modelo_asociado = models.ForeignKey(Modelo, on_delete=models.CASCADE, null=True, blank=True, help_text="OPCIONAL: Aplicar este plan a todos los activos de ESTE MODELO.")
    tipo_activo_asociado = models.ForeignKey(TipoActivo, on_delete=models.CASCADE, null=True, blank=True, help_text="OPCIONAL: Aplicar este plan a todos los activos de ESTE TIPO y sus subtipos.")
    frecuencia_valor = models.PositiveIntegerField(default=1)
    frecuencia_unidad = models.CharField(max_length=10, choices=FRECUENCIA_UNIDAD, default='MESES')
    fecha_inicio_plan = models.DateField(help_text="Fecha a partir de la cual el plan debe empezar a generar OTs.")
    is_active = models.BooleanField(default=True, help_text="Desmarcar para desactivar este plan.")

    def __str__(self):
        return self.nombre_plan

    def clean(self):
        asociaciones = [self.activo_especifico, self.modelo_asociado, self.tipo_activo_asociado]
        if sum(a is not None for a in asociaciones) != 1:
            raise ValidationError("Debe asociar el plan a exactamente una opción: un Activo Específico, un Modelo, o un Tipo de Activo.")

    class Meta:
        verbose_name = "Plantilla de Mantenimiento Preventivo"
        verbose_name_plural = "Plantillas de Mantenimiento Preventivo"

# --- NUEVO MODELO: ManoDeObraPlan ---
class ManoDeObraPlan(models.Model):
    plan_mp = models.ForeignKey(PlanMantenimientoPreventivo, on_delete=models.CASCADE, related_name="mano_de_obra_requerida")
    especialidad = models.ForeignKey(Especialidad, on_delete=models.PROTECT)
    cantidad_personal = models.PositiveIntegerField(default=1)
    horas_estimadas = models.DecimalField(max_digits=5, decimal_places=2, help_text="Horas estimadas por persona para esta tarea")

    @property
    def horas_hombre_estimadas(self):
        return self.cantidad_personal * self.horas_estimadas

    def __str__(self):
        return f"{self.cantidad_personal} x {self.especialidad.nombre} ({self.horas_estimadas} hrs cada uno)"

    class Meta:
        verbose_name = "Requerimiento de Mano de Obra"
        verbose_name_plural = "Requerimientos de Mano de Obra"
        unique_together = ('plan_mp', 'especialidad') # Un plan solo puede tener un requerimiento por especialidad

class TareaMantenimientoPreventivo(models.Model):
    # ... (modelo sin cambios)
    activo = models.ForeignKey(Activo, on_delete=models.CASCADE, related_name='tareas_mp')
    plan_mp = models.ForeignKey(PlanMantenimientoPreventivo, on_delete=models.CASCADE, related_name='tareas')
    proxima_ejecucion = models.DateField()
    ultima_ejecucion = models.DateField(null=True, blank=True)
    
    def __str__(self):
        return f"Tarea de '{self.plan_mp.nombre_plan}' para {self.activo.codigo_inventario_iop}"

    class Meta:
        unique_together = ('activo', 'plan_mp')
        verbose_name = "Tarea de MP por Activo"
        verbose_name_plural = "Tareas de MP por Activo"