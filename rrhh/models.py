from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from assets.models import Activo, TipoActivo, Modelo, Ubicacion

class Empleado(models.Model):
    """
    Represents an employee in the organization.

    This model links to the built-in `User` model and stores additional
    employee-specific information, such as their full name, identification
    number, job title, and employment status.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='empleado_perfil')
    nombre_completo = models.CharField(max_length=255)
    identificacion = models.CharField(max_length=100, unique=True, help_text="Número de identificación del empleado")
    puesto = models.CharField(max_length=100, help_text="Puesto o cargo del empleado")
    especialidades = models.ManyToManyField('maintenance.Especialidad', blank=True, related_name='empleados')
    fecha_contratacion = models.DateField()
    activo = models.BooleanField(default=True)

    def __str__(self):
        """Returns the string representation of the employee."""
        return self.nombre_completo

    class Meta:
        verbose_name = "Empleado"
        verbose_name_plural = "Empleados"


class HorasTrabajadas(models.Model):
    """
    Records the hours worked by an employee on a specific date.

    This model is used to track labor time, which can be associated with
    specific tasks or projects.
    """
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='horas_trabajadas')
    fecha = models.DateField()
    horas = models.DecimalField(max_digits=5, decimal_places=2, help_text="Número de horas trabajadas en el día")
    descripcion = models.TextField(blank=True, null=True, help_text="Descripción opcional del trabajo realizado")

    def __str__(self):
        """Returns a string representation of the hours worked entry."""
        return f"{self.empleado.nombre_completo} - {self.fecha} - {self.horas} hrs"

    class Meta:
        verbose_name = "Horas Trabajadas"
        verbose_name_plural = "Horas Trabajadas"
        unique_together = ('empleado', 'fecha')

class AsignacionEmpleadoActivo(models.Model):
    """
    Represents the assignment of an asset to an employee.

    This model tracks which employee is responsible for which asset and the
    duration of the assignment.
    """
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='asignaciones_activos')
    activo = models.ForeignKey(Activo, on_delete=models.CASCADE, related_name='asignaciones_empleados')
    fecha_asignacion = models.DateField(auto_now_add=True)
    fecha_desasignacion = models.DateField(null=True, blank=True)

    def clean(self):
        """
        Ensures that an asset is not actively assigned to more than one employee at a time.

        Raises:
            ValidationError: If the asset is already actively assigned to another employee.
        """
        # Validar que no haya otra asignación activa para el mismo activo
        if not self.fecha_desasignacion:
            asignaciones_activas = AsignacionEmpleadoActivo.objects.filter(
                activo=self.activo,
                fecha_desasignacion__isnull=True
            ).exclude(pk=self.pk)
            if asignaciones_activas.exists():
                raise ValidationError(f"El activo '{self.activo}' ya está asignado a otro empleado.")

    def __str__(self):
        """Returns a string representation of the asset assignment."""
        estado = "Activo" if not self.fecha_desasignacion else f"Desasignado el {self.fecha_desasignacion}"
        return f"{self.empleado.nombre_completo} - {self.activo.descripcion} ({estado})"

    class Meta:
        verbose_name = "Asignación Empleado-Activo"
        verbose_name_plural = "Asignaciones Empleado-Activo"
        unique_together = ('empleado', 'activo', 'fecha_asignacion')
