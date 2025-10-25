# assets/models.py
from django.db import models
from django.contrib.auth.models import User
from mptt.models import MPTTModel, TreeForeignKey

# ... (Los modelos Marca, Institucion, Ubicacion, TipoActivo, EstadoActivo, Modelo no cambian) ...

class Marca(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    def __str__(self):
        return self.nombre

class Institucion(models.Model):
    nombre = models.CharField(max_length=200, unique=True)
    acronimo = models.CharField(max_length=20, blank=True)
    def __str__(self):
        return self.nombre

class Ubicacion(MPTTModel):
    nombre = models.CharField(max_length=150, help_text="Nombre descriptivo de la ubicación (Ej: Torre 1, Piso 5, Oficina 501)")
    descripcion = models.TextField(blank=True, help_text="Detalles adicionales sobre la ubicación")
    padre = TreeForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='hijos', help_text="Ubicación contenedora (Ej: El padre de 'Piso 5' es 'Torre 1')")
    class MPTTMeta:
        order_insertion_by = ['nombre']
        parent_attr = 'padre'
    class Meta:
        unique_together = ('nombre', 'padre',)
        verbose_name_plural = "Ubicaciones"
    def __str__(self):
        return self.nombre

class TipoActivo(MPTTModel):
    nombre = models.CharField(max_length=100, help_text="Ej: Equipo HVAC, Mobiliario de Oficina")
    codigo_universal = models.CharField(max_length=50, unique=True, help_text="Código según clasificación acordada (KPI IE-17)")
    padre = TreeForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='hijos', help_text="Categoría padre (Ej: 'UMA' es hijo de 'Equipo HVAC')")
    class MPTTMeta:
        order_insertion_by = ['nombre']
        parent_attr = 'padre'
    def __str__(self):
        return self.nombre
        
class EstadoActivo(models.Model):
    nombre = models.CharField(max_length=50, unique=True, help_text="Ej: Operativo, En Mantenimiento, En Baja")
    def __str__(self):
        return self.nombre

class Modelo(models.Model):
    marca = models.ForeignKey(Marca, on_delete=models.CASCADE, related_name='modelos')
    nombre = models.CharField(max_length=100)
    especificaciones = models.TextField(blank=True, help_text="Detalles técnicos o características del modelo")
    tipo_activo = TreeForeignKey(TipoActivo, on_delete=models.CASCADE, related_name='modelos', help_text="Tipo de activo al que pertenece este modelo")
    class Meta:
        unique_together = ('marca', 'nombre', 'tipo_activo')
    def __str__(self):
        return f"{self.marca.nombre} - {self.nombre} ({self.tipo_activo.nombre})"


class Activo(models.Model):
    codigo_inventario_iop = models.CharField(max_length=100, unique=True, help_text="Código único asignado por el IOP")
    descripcion = models.CharField(max_length=255, help_text="Nombre claro y descriptivo del bien")
    
    # --- CAMPO DE IMAGEN AÑADIDO ---
    imagen = models.ImageField(upload_to='activos_imagenes/', null=True, blank=True, verbose_name="Imagen del Activo")
    codigo = models.CharField(max_length=100, blank=True, help_text="Código adicional o secundario (opcional)")
    tipo_activo = TreeForeignKey(TipoActivo, on_delete=models.PROTECT, related_name="activos")
    marca = models.ForeignKey(Marca, on_delete=models.PROTECT, null=True, blank=True)
    modelo = models.ForeignKey(Modelo, on_delete=models.PROTECT, null=True, blank=True)
    numero_serie = models.CharField(max_length=100, blank=True, help_text="Dejar en blanco si es 'NA'")
    ubicacion = TreeForeignKey(Ubicacion, on_delete=models.SET_NULL, null=True, blank=True, related_name="activos")
    institucion = models.ForeignKey(Institucion, on_delete=models.SET_NULL, null=True, blank=True, help_text="Institución que utiliza o a la que está asignado el activo")
    estado = models.ForeignKey(EstadoActivo, on_delete=models.PROTECT, related_name="activos")
    fecha_adquisicion = models.DateField(help_text="Fecha de compra o incorporación",null = True, blank=True)
    fecha_puesta_en_marcha = models.DateField(null=True, blank=True)
    costo_adquisicion = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.codigo_inventario_iop} - {self.descripcion}"

class HistorialCambioActivo(models.Model):
    # ... (sin cambios) ...
    activo = models.ForeignKey(Activo, on_delete=models.CASCADE, related_name="historial_cambios")
    fecha_hora_cambio = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(User, on_delete=models.PROTECT)
    campo_modificado = models.CharField(max_length=100)
    valor_anterior = models.TextField(blank=True, null=True)
    valor_nuevo = models.TextField(blank=True, null=True)
    motivo_justificacion = models.TextField()
    def __str__(self):
        return f"Cambio en {self.activo.codigo_inventario_iop} el {self.fecha_hora_cambio.strftime('%Y-%m-%d %H:%M')}"