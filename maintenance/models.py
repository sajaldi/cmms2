# maintenance/models.py
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from assets.models import Activo, TipoActivo, Modelo, Ubicacion

class Especialidad(models.Model):
    """
    Represents a specialization or skill for maintenance personnel.

    Examples include Electrician, HVAC Mechanic, or General Assistant.
    This is used to classify labor and assign appropriate personnel to tasks.
    """
    nombre = models.CharField(max_length=100, unique=True, help_text="Ej: Electricista, Mecánico HVAC, Ayudante General")
    descripcion = models.TextField(blank=True)

    def __str__(self):
        """Returns the string representation of the specialty."""
        return self.nombre

    class Meta:
        verbose_name = "Especialidad de Mano de Obra"
        verbose_name_plural = "Especialidades de Mano de Obra"


class OrdenTrabajo(models.Model):
    """
    Represents a work order for maintenance tasks.

    A work order is created to address a specific problem or perform a
    scheduled task on an asset. It tracks the type of maintenance, its status,
    priority, and the personnel involved.
    """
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

    horas_hombre_reales = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Total de horas-hombre utilizadas para completar la OT")

    def __str__(self):
        """Returns the string representation of the work order."""
        return f"OT-{self.pk:05d} - {self.activo.descripcion}"

    class Meta:
        verbose_name = "Orden de Trabajo"
        verbose_name_plural = "Órdenes de Trabajo"


class PlanMantenimientoPreventivo(models.Model):
    """
    Defines a template for preventive maintenance plans.

    A plan specifies a set of tasks, their frequency, and the type of assets
    it applies to. It is used to automatically generate `OrdenTrabajo` instances.
    """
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
        """Returns the string representation of the maintenance plan."""
        return self.nombre_plan

    def clean(self):
        """
        Validates that the plan is associated with exactly one type of target.

        A plan must be linked to either a specific asset, a model, or a type
        of asset, but not more than one.

        Raises:
            ValidationError: If the plan is not associated with exactly one target type.
        """
        asociaciones = [self.activo_especifico, self.modelo_asociado, self.tipo_activo_asociado]
        if sum(a is not None for a in asociaciones) != 1:
            raise ValidationError("Debe asociar el plan a exactamente una opción: un Activo Específico, un Modelo, o un Tipo de Activo.")

    class Meta:
        verbose_name = "Plantilla de Mantenimiento Preventivo"
        verbose_name_plural = "Plantillas de Mantenimiento Preventivo"

class ManoDeObraPlan(models.Model):
    """
    Specifies the labor requirements for a preventive maintenance plan.

    This model links a specialty to a maintenance plan, defining how many
    people with that skill are needed and the estimated hours for the task.
    """
    plan_mp = models.ForeignKey(PlanMantenimientoPreventivo, on_delete=models.CASCADE, related_name="mano_de_obra_requerida")
    especialidad = models.ForeignKey(Especialidad, on_delete=models.PROTECT)
    cantidad_personal = models.PositiveIntegerField(default=1)
    horas_estimadas = models.DecimalField(max_digits=5, decimal_places=2, help_text="Horas estimadas por persona para esta tarea")

    @property
    def horas_hombre_estimadas(self):
        """
        Calculates the total estimated man-hours for this labor requirement.

        Returns:
            The product of the number of personnel and the estimated hours.
        """
        return self.cantidad_personal * self.horas_estimadas

    def __str__(self):
        """Returns a string representation of the labor requirement."""
        return f"{self.cantidad_personal} x {self.especialidad.nombre} ({self.horas_estimadas} hrs cada uno)"

    class Meta:
        verbose_name = "Requerimiento de Mano de Obra"
        verbose_name_plural = "Requerimientos de Mano de Obra"
        unique_together = ('plan_mp', 'especialidad')

class TareaMantenimientoPreventivo(models.Model):
    """
    Represents a scheduled preventive maintenance task for a specific asset.

    This model is generated based on a `PlanMantenimientoPreventivo` and
    tracks when the next maintenance is due for a particular asset.
    """
    activo = models.ForeignKey(Activo, on_delete=models.CASCADE, related_name='tareas_mp')
    plan_mp = models.ForeignKey(PlanMantenimientoPreventivo, on_delete=models.CASCADE, related_name='tareas')
    proxima_ejecucion = models.DateField()
    ultima_ejecucion = models.DateField(null=True, blank=True)
    
    def __str__(self):
        """Returns a string representation of the preventive maintenance task."""
        return f"Tarea de '{self.plan_mp.nombre_plan}' para {self.activo.codigo_inventario_iop}"

    class Meta:
        unique_together = ('activo', 'plan_mp')
        verbose_name = "Tarea de MP por Activo"
        verbose_name_plural = "Tareas de MP por Activo"
