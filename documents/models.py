import os
from django.db import models
from django.conf import settings
from mptt.models import MPTTModel, TreeForeignKey


class Disciplina(models.Model):
    """
    Represents a discipline within the organization.

    Disciplines are high-level categories used to classify documents,
    such as Mechanics, Electrical, or Instrumentation.
    """
    nombre = models.CharField(
        max_length=100,
        unique=True,
        help_text='Ej: Mecánica, Eléctrica, Instrumentación'
    )
    descripcion = models.TextField(
        null=True,
        blank=True,
        help_text='Descripción de la disciplina.'
    )

    class Meta:
        verbose_name = 'Disciplina'
        verbose_name_plural = 'Disciplinas'
        ordering = ['nombre']

    def __str__(self):
        """Returns the string representation of the discipline."""
        return self.nombre


class Subdisciplina(models.Model):
    """
    Represents a sub-discipline that belongs to a specific discipline.

    Sub-disciplines provide a more granular classification, such as
    Motors, Transformers, or Valves.
    """
    nombre = models.CharField(
        max_length=100,
        help_text='Ej: Motores, Transformadores, Válvulas'
    )
    descripcion = models.TextField(
        null=True,
        blank=True,
        help_text='Descripción de la subdisciplina.'
    )
    disciplina = models.ForeignKey(
        Disciplina,
        on_delete=models.PROTECT,
        related_name='subdisciplinas'
    )

    class Meta:
        verbose_name = 'Subdisciplina'
        verbose_name_plural = 'Subdisciplinas'
        ordering = ['disciplina__nombre', 'nombre']
        unique_together = ['nombre', 'disciplina']

    def __str__(self):
        """Returns the string representation of the sub-discipline."""
        return f"{self.disciplina.nombre} - {self.nombre}"


def ruta_archivo_documento(instance, filename):
    """
    Generates the upload path for a document's file.

    The path is structured as: documents/YYYY/MM/DD/tipo_documento/filename

    Args:
        instance: The `VersionDocumento` instance being saved.
        filename: The original filename of the uploaded file.

    Returns:
        A string representing the new upload path.
    """
    fecha = instance.creado_en
    tipo_documento = instance.documento.tipo_documento.nombre.lower().replace(' ', '_')
    return os.path.join('documents', str(fecha.year), str(fecha.month), str(fecha.day), tipo_documento, filename)


class TipoDocumento(models.Model):
    """
    Represents the type of a document.

    Examples include contracts, operation manuals, or specific forms.
    """
    nombre = models.CharField(
        max_length=100,
        unique=True,
        help_text='Ej: Contrato, Manual de Operación, Planilla IHSS'
    )
    descripcion = models.TextField(
        null=True,
        blank=True,
        help_text='Descripción del tipo de documento.'
    )

    class Meta:
        verbose_name = 'Tipo de Documento'
        verbose_name_plural = 'Tipos de Documento'
        ordering = ['nombre']

    def __str__(self):
        """Returns the string representation of the document type."""
        return self.nombre


class EstadoDocumento(models.Model):
    """

    Represents the status of a document.

    Examples include 'Current', 'Under Review', or 'Expired'.
    """
    nombre = models.CharField(
        max_length=50,
        unique=True,
        help_text='Ej: Vigente, En Revisión, Vencido'
    )
    descripcion = models.TextField(
        null=True,
        blank=True,
        help_text='Descripción del estado del documento.'
    )

    class Meta:
        verbose_name = 'Estado de Documento'
        verbose_name_plural = 'Estados de Documento'
        ordering = ['nombre']

    def __str__(self):
        """Returns the string representation of the document status."""
        return self.nombre


class Documento(models.Model):
    """
    Represents the core document entity.

    This model holds metadata about a document, such as its code, name,
    type, status, and associations with other modules like assets,
    locations, or work orders. It links to one or more `VersionDocumento`
    instances which contain the actual files.
    """
    codigo_documento = models.CharField(
        max_length=50,
        unique=True,
        null=True,
        blank=True,
        help_text='Código único para el documento.'
    )
    nombre = models.CharField(
        max_length=255,
        help_text='Nombre descriptivo del documento.'
    )
    descripcion = models.TextField(null=True, blank=True)
    tipo_documento = models.ForeignKey(
        TipoDocumento,
        on_delete=models.PROTECT,
        related_name='documentos'
    )
    estado_documento = models.ForeignKey(
        EstadoDocumento,
        on_delete=models.PROTECT,
        related_name='documentos'
    )
    disciplina = models.ForeignKey(
        Disciplina,
        on_delete=models.PROTECT,
        related_name='documentos',
        null=True,
        blank=True
    )
    subdisciplina = models.ForeignKey(
        Subdisciplina,
        on_delete=models.PROTECT,
        related_name='documentos',
        null=True,
        blank=True
    )
    fecha_emision = models.DateField(null=True, blank=True)
    fecha_vencimiento = models.DateField(
        null=True,
        blank=True,
        help_text='Importante para contratos, pólizas, etc.'
    )
    
    # Relaciones con otros módulos
    activo_asociado = models.ForeignKey(
        'assets.Activo',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos'
    )
    ubicacion_asociada = models.ForeignKey(
        'assets.Ubicacion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos'
    )
    ot_asociada = models.ForeignKey(
        'maintenance.OrdenTrabajo',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos'
    )
    
    # Campos de auditoría
    responsable_carga = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='documentos_cargados'
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Documento'
        verbose_name_plural = 'Documentos'
        ordering = ['-creado_en']

    def __str__(self):
        """Returns the string representation of the document."""
        return f"{self.codigo_documento or 'Sin código'} - {self.nombre}"

    def get_version_actual(self):
        """
        Retrieves the current version of the document.

        Returns:
            The `VersionDocumento` instance marked as the current version,
            or None if no version is marked as current.
        """
        return self.versiones.filter(es_version_actual=True).first()


class VersionDocumento(models.Model):
    """
    Represents a specific version of a document.

    Each instance holds a file, a version number, and comments for a
    `Documento`. One version can be marked as the current one.
    """
    documento = models.ForeignKey(
        Documento,
        on_delete=models.CASCADE,
        related_name='versiones'
    )
    archivo = models.FileField(upload_to=ruta_archivo_documento)
    numero_version = models.PositiveIntegerField(default=1)
    comentarios_version = models.TextField(
        null=True,
        blank=True,
        help_text="Ej: 'Versión inicial firmada', 'Se corrige cláusula 3.2'"
    )
    es_version_actual = models.BooleanField(
        default=True,
        help_text='Indica si esta es la versión vigente del documento.'
    )
    usuario_version = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='versiones_cargadas'
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Versión de Documento'
        verbose_name_plural = 'Versiones de Documento'
        ordering = ['-creado_en']
        unique_together = ['documento', 'numero_version']

    def __str__(self):
        """Returns the string representation of the document version."""
        return f"{self.documento.nombre} - v{self.numero_version}"

    def save(self, *args, **kwargs):
        """
        Overrides the default save method to manage the current version.

        If this version is being set as the current one, this method ensures
        that all other versions of the same document are marked as not
        current.
        """
        # Si es la versión actual, desactiva las otras versiones
        if self.es_version_actual:
            VersionDocumento.objects.filter(
                documento=self.documento,
                es_version_actual=True
            ).exclude(id=self.id).update(es_version_actual=False)
        super().save(*args, **kwargs)
