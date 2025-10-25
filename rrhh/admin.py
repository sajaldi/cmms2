from django.contrib import admin

# Register your models here.
#agrega los modelos del modulo de Recursos Humanos (RRHH) al admin de Django
from .models import Empleado, HorasTrabajadas, AsignacionEmpleadoActivo
admin.site.register(Empleado)
admin.site.register(HorasTrabajadas)
admin.site.register(AsignacionEmpleadoActivo)
    