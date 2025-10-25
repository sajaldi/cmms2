# maintenance/management/commands/generate_mp_ots.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from dateutil.relativedelta import relativedelta
from maintenance.models import PlanMantenimientoPreventivo, TareaMantenimientoPreventivo, OrdenTrabajo
from assets.models import Activo

class Command(BaseCommand):
    help = 'Genera Órdenes de Trabajo para el Mantenimiento Preventivo vencido y actualiza las tareas.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS("--- Iniciando Proceso de Mantenimiento Preventivo ---"))
        today = timezone.now().date()

        self.sincronizar_tareas_mp()
        self.generar_ots_vencidas(today)

        self.stdout.write(self.style.SUCCESS("--- Proceso de Mantenimiento Preventivo Finalizado ---"))

    def sincronizar_tareas_mp(self):
        self.stdout.write("Paso 1: Sincronizando planes y activos...")
        created_count = 0
        for plan in PlanMantenimientoPreventivo.objects.filter(is_active=True):
            activos_del_plan = Activo.objects.none()

            # --- LÓGICA DE ASOCIACIÓN ACTUALIZADA ---
            if plan.activo_especifico:
                activos_del_plan = Activo.objects.filter(pk=plan.activo_especifico.pk)
            elif plan.modelo_asociado:
                activos_del_plan = Activo.objects.filter(modelo=plan.modelo_asociado)
            elif plan.tipo_activo_asociado:
                activos_del_plan = Activo.objects.filter(tipo_activo__in=plan.tipo_activo_asociado.get_descendants(include_self=True))
            # --- FIN DE LA LÓGICA DE ASOCIACIÓN ---

            for activo in activos_del_plan:
                tarea, created = TareaMantenimientoPreventivo.objects.get_or_create(
                    activo=activo,
                    plan_mp=plan,
                    defaults={'proxima_ejecucion': plan.fecha_inicio_plan}
                )
                if created:
                    created_count += 1
                    self.stdout.write(f"  -> Creada nueva tarea para '{activo.codigo_inventario_iop}' bajo el plan '{plan.nombre_plan}'")
        self.stdout.write(f"Sincronización completada. {created_count} nuevas tareas creadas.")

    def generar_ots_vencidas(self, today):
        self.stdout.write(f"Paso 2: Buscando tareas vencidas para la fecha: {today.strftime('%Y-%m-%d')}")
        tareas_vencidas = TareaMantenimientoPreventivo.objects.filter(proxima_ejecucion__lte=today, plan_mp__is_active=True)
        
        ot_count = 0
        for tarea in tareas_vencidas:
            if OrdenTrabajo.objects.filter(activo=tarea.activo, plan_mp_origen=tarea.plan_mp, estado__in=['ABIERTA', 'ASIGNADA', 'EN_PROCESO']).exists():
                self.stdout.write(self.style.WARNING(f"  -> Omitiendo OT para '{tarea.activo.codigo_inventario_iop}', ya existe una OT abierta para este plan."))
                continue

            ot = OrdenTrabajo.objects.create(
                activo=tarea.activo,
                tipo_mantenimiento='PREVENTIVO',
                descripcion_problema=f"MP Planificado: {tarea.plan_mp.nombre_plan}\n\n"
                                    f"Tareas a realizar:\n{tarea.plan_mp.descripcion_tareas}",
                plan_mp_origen=tarea.plan_mp
            )
            
            tarea.ultima_ejecucion = today
            if tarea.plan_mp.frecuencia_unidad == 'DIAS':
                tarea.proxima_ejecucion = today + timedelta(days=tarea.plan_mp.frecuencia_valor)
            elif tarea.plan_mp.frecuencia_unidad == 'SEMANAS':
                tarea.proxima_ejecucion = today + timedelta(weeks=tarea.plan_mp.frecuencia_valor)
            elif tarea.plan_mp.frecuencia_unidad == 'MESES':
                tarea.proxima_ejecucion = today + relativedelta(months=tarea.plan_mp.frecuencia_valor)
            elif tarea.plan_mp.frecuencia_unidad == 'ANOS':
                tarea.proxima_ejecucion = today + relativedelta(years=tarea.plan_mp.frecuencia_valor)
            
            tarea.save()
            ot_count += 1
            self.stdout.write(self.style.SUCCESS(f"  -> Creada OT {ot.id} para el activo '{tarea.activo.codigo_inventario_iop}'"))

        self.stdout.write(f"Generación de OTs completada. {ot_count} nuevas Órdenes de Trabajo creadas.")