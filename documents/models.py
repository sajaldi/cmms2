import os
from django.db import models
from django.conf import settings
from mptt.models import MPTTModel, TreeForeignKey


class Disciplina(models.Model):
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
        return self.nombre


class Subdisciplina(models.Model):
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
        return f"{self.disciplina.nombre} - {self.nombre}"


def ruta_archivo_documento(instance, filename):
    """
    Función para generar la ruta de almacenamiento para los archivos de documentos.
    La ruta tendrá el formato: documents/YYYY/MM/DD/tipo_documento/filename
    """
    fecha = instance.creado_en
    tipo_documento = instance.documento.tipo_documento.nombre.lower().replace(' ', '_')
    return os.path.join('documents', str(fecha.year), str(fecha.month), str(fecha.day), tipo_documento, filename)


class TipoDocumento(models.Model):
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
        return self.nombre


class EstadoDocumento(models.Model):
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
        return self.nombre


class Documento(models.Model):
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
        return f"{self.codigo_documento or 'Sin código'} - {self.nombre}"

    def get_version_actual(self):
        return self.versiones.filter(es_version_actual=True).first()


class VersionDocumento(models.Model):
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
        return f"{self.documento.nombre} - v{self.numero_version}"

    def save(self, *args, **kwargs):
        # Si es la versión actual, desactiva las otras versiones
        if self.es_version_actual:
            VersionDocumento.objects.filter(
                documento=self.documento,
                es_version_actual=True
            ).exclude(id=self.id).update(es_version_actual=False)
        super().save(*args, **kwargs)
