from django.shortcuts import render
from datetime import date
from .models import Pantalla
from Requerimientos.models import Requerimientos
from collections import defaultdict

def inicio(request):
    asignaciones = Pantalla.objects.all()
    datos = defaultdict(list)
    # Agrupar las asignaciones por id_requerimiento_id
    for asignacion in asignaciones:
        datos[asignacion.id_requerimiento_id].append(asignacion)

    # Obtener todos los requerimientos en una sola consulta
    requerimiento_ids = datos.keys()
    requerimientos = Requerimientos.objects.filter(id__in=requerimiento_ids)

    # Crear un diccionario de requerimientos para un acceso rápido
    requerimientos_dict = {req.id: req for req in requerimientos}

    # Construir el diccionario final groups
    groups = {
        req_id: {'requerimiento': requerimientos_dict[req_id], 'asignaciones': asignaciones}
        for req_id, asignaciones in datos.items()
    }

    # Pasar el diccionario groups al contexto del template
    return render(request, 'Pantalla/talma.html', {'groups': groups})
