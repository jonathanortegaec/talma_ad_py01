import os
from django.shortcuts import render
from .models import Aerolinea
import pandas as pd
from django.http import HttpResponse, JsonResponse
import json
import logging
from . models import Requerimientos
from .models import ReglasNegocio 
from datetime import datetime
import dateutil.parser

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
    print(os.getcwd())
    today = datetime.today()
    year = today.year
    month = today.month
    day = today.day
    for row in Requerimientos.objects.filter(eta__year=year, eta__month=month, eta__day=day):
        return JsonResponse(row)
    return JsonResponse({'status_server': 'error', 'message': 'No hay requerimientos.'})
    #id_aerolinea=Aerolinea.objects.get(nombre=row['Aerolinea'])