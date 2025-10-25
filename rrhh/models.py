from django.db import models

# Create your models here.
#Estos son los modelos del modulo de Recursos Humanos (RRHH)
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from assets.models import Activo, TipoActivo, Modelo, Ubicacion

class Empleado(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='empleado_perfil')
    nombre_completo = models.CharField(max_length=255)
    identificacion = models.CharField(max_length=100, unique=True, help_text="Número de identificación del empleado")
    puesto = models.CharField(max_length=100, help_text="Puesto o cargo del empleado")
    especialidades = models.ManyToManyField('maintenance.Especialidad', blank=True, related_name='empleados')
    fecha_contratacion = models.DateField()
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre_completo

    class Meta:
        verbose_name = "Empleado"
        verbose_name_plural = "Empleados"


class HorasTrabajadas(models.Model):
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='horas_trabajadas')
    fecha = models.DateField()
    horas = models.DecimalField(max_digits=5, decimal_places=2, help_text="Número de horas trabajadas en el día")
    descripcion = models.TextField(blank=True, null=True, help_text="Descripción opcional del trabajo realizado")

    def __str__(self):
        return f"{self.empleado.nombre_completo} - {self.fecha} - {self.horas} hrs"

    class Meta:
        verbose_name = "Horas Trabajadas"
        verbose_name_plural = "Horas Trabajadas"
        unique_together = ('empleado', 'fecha')

class AsignacionEmpleadoActivo(models.Model):
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='asignaciones_activos')
    activo = models.ForeignKey(Activo, on_delete=models.CASCADE, related_name='asignaciones_empleados')
    fecha_asignacion = models.DateField(auto_now_add=True)
    fecha_desasignacion = models.DateField(null=True, blank=True)

    def clean(self):
        # Validar que no haya otra asignación activa para el mismo activo
        if not self.fecha_desasignacion:
            asignaciones_activas = AsignacionEmpleadoActivo.objects.filter(
                activo=self.activo,
                fecha_desasignacion__isnull=True
            ).exclude(pk=self.pk)
            if asignaciones_activas.exists():
                raise ValidationError(f"El activo '{self.activo}' ya está asignado a otro empleado.")

    def __str__(self):
        estado = "Activo" if not self.fecha_desasignacion else f"Desasignado el {self.fecha_desasignacion}"
        return f"{self.empleado.nombre_completo} - {self.activo.descripcion} ({estado})"

    class Meta:
        verbose_name = "Asignación Empleado-Activo"
        verbose_name_plural = "Asignaciones Empleado-Activo"
        unique_together = ('empleado', 'activo', 'fecha_asignacion')
