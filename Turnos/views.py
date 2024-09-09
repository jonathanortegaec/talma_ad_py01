import dateutil.parser
from django.shortcuts import render
import pandas as pd
from django.http import HttpResponse, JsonResponse
import sys
import logging
from . models import Turnos 
from Configuracion.models import Configuracion


def turnos_view_form_carga_masiva(request):
    return render(request, 'turnos/form_carga_masiva.html')

def turnos_cargar_archivo(request):
    try:
        if request.method == 'POST':
            archivo_xlsx = request.FILES['import']
            if archivo_xlsx.name.endswith('.csv'):
                df = pd.read_csv(archivo_xlsx, header=0,delimiter=';')

                for _, row in df.iterrows():
                    existe = Configuracion.objects.filter(nombre='TT_'+row['Cargo']).exists()
                    if existe:
                        config_eqv = Configuracion.objects.get(nombre='TT_'+row['Cargo'])
                        row['Cargo'] = config_eqv.valor							
                    Id_turno = row['Id_turno']
                    Cedula = row['Cedula']
                    Inicio = dateutil.parser.parse(row['Inicio'])
                    Fin = dateutil.parser.parse(row['Fin'])
                    Cargo = row['Cargo']
                    Codigo = row['Codigo']

                    empleado, creado = Turnos.objects.update_or_create(
                        id_turno=Id_turno,
                        defaults={
                            'cedula': Cedula,
                            'inicio': Inicio,
                            'fin': Fin,
                            'cargo': Cargo,
                            'codigo': Codigo
                        }
                    )

                return JsonResponse({'status_server': 'success', 'message': 'Los datos se importaron correctamente.'})
            else:
                return JsonResponse({'status_server': 'error', 'message': 'El archivo debe ser un archivo de Excel válido.'})
        else:
            return JsonResponse({'status_server': 'error', 'message': 'Método HTTP no válido.'})

    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logging.error("Error al cargar el archivo de turnoss  : %s - %s", str(e),exc_tb.tb_lineno)
        return JsonResponse({'status_server': 'error', 'message': f'Error al cargar el archivo de turno  : {str(e)}'})
