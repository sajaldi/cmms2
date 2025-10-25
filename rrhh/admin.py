"""
Admin interface for the `rrhh` app.
"""
from django.contrib import admin
from .models import Empleado, HorasTrabajadas, AsignacionEmpleadoActivo

admin.site.register(Empleado)
admin.site.register(HorasTrabajadas)
admin.site.register(AsignacionEmpleadoActivo)
