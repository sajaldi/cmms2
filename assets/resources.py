# assets/resources.py

from import_export import resources, fields
from import_export.widgets import ForeignKeyWidget, Widget

# Importamos los modelos
from .models import Activo, TipoActivo, Ubicacion, EstadoActivo, Institucion, Marca, Modelo

class UbicacionJerarquicaWidget(Widget):
    def __init__(self, separator=' > '):
        self.separator = separator
        super().__init__()

    def clean(self, value, row=None, **kwargs):
        if not value: return None
        nombres = [name.strip() for name in value.split(self.separator)]
        ubicacion_padre = None
        ubicacion_encontrada = None
        for nombre in nombres:
            try:
                ubicacion_encontrada = Ubicacion.objects.get(nombre=nombre, padre=ubicacion_padre)
                ubicacion_padre = ubicacion_encontrada
            except Ubicacion.DoesNotExist: raise ValueError(f"No se pudo encontrar la ubicación: '{value}'. Nivel '{nombre}' no existe.")
            except Ubicacion.MultipleObjectsReturned: raise ValueError(f"Múltiples ubicaciones encontradas para la ruta: '{value}'.")
        return ubicacion_encontrada

    def render(self, value, obj=None, **kwargs):
        if value is None: return ""
        ancestors = value.get_ancestors(include_self=True)
        return self.separator.join([anc.nombre for anc in ancestors])

class MarcaResource(resources.ModelResource):
    class Meta:
        model = Marca
        fields = ('id', 'nombre',)
        import_id_fields = ('nombre',)
        skip_unchanged = True
        report_skipped = True


# --- NUEVO WIDGET JERÁRQUICO PARA TIPO DE ACTIVO ---
class TipoActivoJerarquicoWidget(Widget):
    """
    Widget personalizado para manejar la importación/exportación de Tipos de Activo
    jerárquicos (MPTT) usando su ruta de nombres completa.
    """
    def __init__(self, separator=' > '):
        self.separator = separator
        super().__init__()

    def clean(self, value, row=None, **kwargs):
        if not value:
            return None
        
        nombres = [name.strip() for name in value.split(self.separator)]
        
        tipo_padre = None
        tipo_encontrado = None
        for nombre in nombres:
            try:
                tipo_encontrado = TipoActivo.objects.get(nombre=nombre, padre=tipo_padre)
                tipo_padre = tipo_encontrado
            except TipoActivo.DoesNotExist:
                raise ValueError(f"No se pudo encontrar el Tipo de Activo con la ruta: '{value}'. El nivel '{nombre}' no existe.")
        return tipo_encontrado

    def render(self, value, obj=None, **kwargs):
        if value is None:
            return ""
        ancestors = value.get_ancestors(include_self=True)
        return self.separator.join([anc.nombre for anc in ancestors])

# --- NUEVO RESOURCE PARA TIPO DE ACTIVO ---
class TipoActivoResource(resources.ModelResource):
    # Usamos nuestro nuevo widget para manejar el campo 'padre'
    padre = fields.Field(
        column_name='padre',
        attribute='padre',
        widget=TipoActivoJerarquicoWidget())
        
    class Meta:
        model = TipoActivo
        # Columnas a incluir en el Excel de Tipos de Activo
        fields = ('id', 'nombre', 'codigo_universal', 'padre',)
        # Usa el código universal como identificador único para evitar duplicados
        import_id_fields = ('codigo_universal',)
        skip_unchanged = True
        report_skipped = True
# --- FIN DE CÓDIGO NUEVO ---



class ModeloResource(resources.ModelResource):
    marca = fields.Field(
        column_name='marca',
        attribute='marca',
        widget=ForeignKeyWidget(Marca, 'nombre'))
    
    tipo_activo = fields.Field(
        column_name='tipo_activo',
        attribute='tipo_activo',
        widget=ForeignKeyWidget(TipoActivo, 'nombre'))
        
    class Meta:
        model = Modelo
        fields = ('id', 'marca', 'nombre', 'especificaciones', 'tipo_activo',)
        import_id_fields = ('marca', 'nombre', 'tipo_activo',)
        skip_unchanged = True
        report_skipped = True

class ActivoResource(resources.ModelResource):
    tipo_activo = fields.Field(
        column_name='tipo_activo', attribute='tipo_activo',
        widget=ForeignKeyWidget(TipoActivo, 'nombre'))
        
    marca = fields.Field(
        column_name='marca', attribute='marca',
        widget=ForeignKeyWidget(Marca, 'nombre'))

    modelo = fields.Field(
        column_name='modelo', attribute='modelo',
        widget=ForeignKeyWidget(Modelo, 'nombre'))
    
    

    ubicacion = fields.Field(
        column_name='ubicacion', attribute='ubicacion',
        widget=UbicacionJerarquicaWidget())

    estado = fields.Field(
        column_name='estado', attribute='estado',
        widget=ForeignKeyWidget(EstadoActivo, 'nombre'))
        
    institucion = fields.Field(
        column_name='institucion', attribute='institucion',
        widget=ForeignKeyWidget(Institucion, 'nombre'))

    class Meta:
        model = Activo
        fields = (
            'id', 'codigo_inventario_iop','codigo','descripcion', 'tipo_activo',
            'marca', 'modelo', 'numero_serie', 'ubicacion', 'institucion',
            'estado', 'fecha_adquisicion', 'fecha_puesta_en_marcha', 'costo_adquisicion',
        )
        import_id_fields = ('codigo_inventario_iop',)
        skip_unchanged = True
        report_skipped = True
        skip_diff = True