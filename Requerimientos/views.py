import os
from django.shortcuts import render
from .models import Aerolinea
import pandas as pd
from django.http import HttpResponse, JsonResponse
import json
import logging
from . models import Requerimientos
from TipoRecurso.models import TipoRecurso
from Turnos.models import Turnos
from .models import ReglasNegocio
from datetime import datetime
import dateutil.parser
import numpy
import pytz
from django.utils import timezone

def requerimientos_view_form_carga_masiva(request):
    return render(request, 'requerimientos/form_carga_masiva.html')
def requerimientos_view_form_asignacion_diaria(request):
    return render(request, 'requerimientos/form_asignacion_diaria.html')

def requerimientos_cargar_archivo(request):
    try:
        if request.method == 'POST':
            archivo_xlsx = request.FILES['import']
            if archivo_xlsx.name.endswith('.csv'):
                df = pd.read_csv(archivo_xlsx, header=0,delimiter=';')

                for _, row in df.iterrows():
                    											

                    requerimiento, creado = Requerimientos.objects.update_or_create(
                        id_aerolinea=Aerolinea.objects.get(nombre=row['Aerolinea']),
                        vuelo_llegada=row['Vuelo_llegada'],
                        vuelo_salida=row['Vuelo_salida'],
                        eta=dateutil.parser.parse(row['ETA']),
                        etd=dateutil.parser.parse(row['ETD']),
                        defaults={
                            'aeronave':row['Aeronave'],
                            'matricula':row['Matricula'],
                            'origen':row['Origen'],
                            'destino':row['Destino'],
                            'estacion':row['Estacion'],
                            'pit':row['Pit'],   
                        }
                    )
                return JsonResponse({'status_server': 'success', 'message': 'Los datos se importaron correctamente.'})
            else:
                return JsonResponse({'status_server': 'error', 'message': 'El archivo debe ser un archivo de Excel válido.'})
        else:
            return JsonResponse({'status_server': 'error', 'message': 'Método HTTP no válido.'})

    except Exception as e:
        logging.error("Error al cargar el archivo de requerimientos: %s", str(e))
        return JsonResponse({'status_server': 'error', 'message': f'Error al cargar el archivo de requerimientos: {str(e)}'})

def requerimientos_asignacion_diaria(request):
    today = datetime.today()
    year = today.year
    month = today.month
    day = today.day
    recursos = TipoRecurso.objects.all()
    reqshoy = Requerimientos.objects.filter(eta__year=year)
    totalreqshoy=0
    for requerimiento in reqshoy:
        if requerimiento.eta.year == year and requerimiento.eta.month == month and requerimiento.eta.day == day:
            totalreqshoy=totalreqshoy+1

    #D = [[[0] * len(recursos)] * len(reqshoy)]
    D = []
    S = [ [ 0 for i in range(totalreqshoy) ] for j in range(totalreqshoy) ]
    H = {}
    i=0
    k=0
    cane = ""
    for requerimiento in reqshoy:
        if requerimiento.eta.year == year and requerimiento.eta.month == month and requerimiento.eta.day == day:
            #D = numpy.vstack([D, [[0] * len(recursos)]])
            rn = ReglasNegocio.objects.get(origen=requerimiento.origen,destino=requerimiento.destino,id_aerolinea_id=requerimiento.id_aerolinea)
            D.append([0]* len(recursos))
            for j,recurso in enumerate(recursos):    
                for servicio in requerimiento.servicios.all():
                    cane+="servicio"+str(servicio.id)
                    if rn.reglasrecursos_set.filter(tiporecurso_id=recurso.id).exists():
                        D[i][j]=rn.reglasrecursos_set.get(tiporecurso_id=recurso.id).cantidad
            k=0
            id = requerimiento.id
            for requerimientoB in reqshoy:
                if requerimientoB.eta.year == year and requerimientoB.eta.month == month and requerimientoB.eta.day == day:
                    idB = requerimientoB.id
                    if requerimientoB.id != requerimiento.id:
                        rnB = ReglasNegocio.objects.get(origen=requerimientoB.origen,destino=requerimientoB.destino,id_aerolinea_id=requerimientoB.id_aerolinea)
                        if( (requerimiento.eta - pd.Timedelta(minutes=rn.tiempo_antes))<= (requerimientoB.etd + pd.Timedelta(minutes=rnB.tiempo_despues))
                            and (requerimiento.etd + pd.Timedelta(minutes=rn.tiempo_despues)) >= (requerimientoB.eta - pd.Timedelta(minutes=rnB.tiempo_antes))):
                            S[i][k] = 1
                    k=k+1
            i=i+1
    
    #ahora H
    turnos = Turnos.objects.all()
    date_format = "%d/%m/%Y %H:%M"
    j=0
    for turno in turnos:
        inicio_object = datetime.strptime(turno.inicio, date_format)
        inicio_object = timezone.make_aware(inicio_object, timezone.get_current_timezone())
        fin_object = datetime.strptime(turno.fin, date_format)
        fin_object = timezone.make_aware(fin_object, timezone.get_current_timezone())

        now = timezone.now()
        start_of_day = now.astimezone(inicio_object.tzinfo).replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = now.astimezone(inicio_object.tzinfo).replace(hour=23, minute=59, second=59, microsecond=999999)

        # Verificar si la fecha está dentro del día actual
        if start_of_day <= inicio_object <= end_of_day:
            at= [0]*len(recursos)
            for i,recurso in enumerate(recursos):
                if recurso.codigo==turno.codigo :
                    at[i]=1
            H[j] = at
            j=j+1
    if(i>0):
        return JsonResponse({'status_server': 'error', 'message': 'Hola'+str(len(D)) +" "+cane})
    else:
        return JsonResponse({'status_server': 'error', 'message': 'No hay requerimientos para la fecha: '+str(year)+"/"+str(month)+"/"+str(day)})
        
    #id_aerolinea=Aerolinea.objects.get(nombre=row['Aerolinea'])