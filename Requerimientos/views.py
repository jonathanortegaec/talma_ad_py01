import os
import sys
from django.shortcuts import render
from Aerolinea.models import Aerolinea
from TipoCelula.models import TipoCelula
import pandas as pd
from django.http import HttpResponse, JsonResponse
import json
import logging
from . models import Requerimientos
from TipoRecurso.models import TipoRecurso
from TipoServicio.models import TipoServicio
from Turnos.models import Turnos
from ReglasNegocio.models import ReglasNegocio
from Pantalla.models import Pantalla
from Configuracion.models import Configuracion
from datetime import datetime as dt
import dateutil.parser
import numpy as np
import xpress as xp
from django.utils import timezone
import requests
import zoneinfo
import datetime
from django.db.models.functions import Coalesce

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
                resultado = ""
                for _, row in df.iterrows():
                    aerolinea = Aerolinea.objects.get(nombre=row['Aerolinea'])
                    tipocelula = TipoCelula.objects.get(nombre=row['TipoCelula'])
                    tiposervicio = TipoServicio.objects.get(nombre=row['Requerimiento'])
                    rn = ReglasNegocio.objects.filter(id_celula_id=tipocelula.id,id_aerolinea_id=aerolinea.id,id_tipo_servicio_id=tiposervicio.id).exists()
                    if rn:
                        requerimiento, creado = Requerimientos.objects.update_or_create(
                            id_aerolinea=aerolinea,
                            id_celula=tipocelula,
                            vuelo_llegada=row['Vuelo_llegada'],
                            vuelo_salida=row['Vuelo_salida'],
                            id_servicio=tiposervicio,
                            #eta=dateutil.parser.parse(row['ETA']) if pd.notna(row['ETA']) and pd.notnull(row['ETA']) and row['ETA'] != "" else "",
                            #etd=dateutil.parser.parse(row['ETD']) if pd.notna(row['ETD']) and pd.notnull(row['ETD']) and row['ETD'] != "" else "",
                            eta=timezone.make_aware(dt.strptime(row['ETA'], "%d/%m/%Y %H:%M")) if pd.notna(row['ETA']) and pd.notnull(row['ETA']) and row['ETA'] != "" else None,
                            etd=timezone.make_aware(dt.strptime(row['ETD'], "%d/%m/%Y %H:%M")) if pd.notna(row['ETD']) and pd.notnull(row['ETD']) and row['ETD'] != "" else None,
                            defaults={
                                'aeronave':row['Aeronave'],
                                'matricula':row['Matricula'],
                                'estacion':row['Estacion'],
                                'pit':row['Pit'],
                            }

                    )
                    else:
                        resultado=resultado+"<br>La línea "+str(_+1)+" no tiene una regla de negocio"
                return JsonResponse({'status_server': 'success', 'message': 'Los datos se importaron correctamente.'+resultado})
            else:
                return JsonResponse({'status_server': 'error', 'message': 'El archivo debe ser un archivo de Excel válido.'})
        else:
            return JsonResponse({'status_server': 'error', 'message': 'Método HTTP no válido.'})

    except Exception as e:
        exc_type, exc_obj, exc_tb = sys.exc_info()
        logging.error("Error al cargar el archivo de requerimientos  : %s - %s", str(e),exc_tb.tb_lineno)
        return JsonResponse({'status_server': 'error', 'message': f' Error al cargar el archivo de requerimientos: {str(e),exc_tb.tb_lineno,exc_obj.args.__str__}'})

def requerimientos_asignacion_diaria(request):
    config_estado_servicio = Configuracion.objects.get(nombre='MARCACIONES_SERVICIO')
    if config_estado_servicio.valor == 'ON':
        traerTurnosApi()

    today = datetime.datetime.today()
    year = today.year
    month = today.month
    day = today.day
    utc = zoneinfo.ZoneInfo('UTC')
    now = datetime.datetime.now().replace(tzinfo=utc)

    config_ha = Configuracion.objects.get(nombre='horas_antes')
    config_hd = Configuracion.objects.get(nombre='horas_despues')

    recursos = TipoRecurso.objects.all()
    reqshoy = Requerimientos.objects.annotate(fecha=Coalesce('eta', 'etd')).filter(fecha__year=year)
    reqshoy = reqshoy.annotate(fecha=Coalesce('eta', 'etd')).filter(fecha__month=month)
    reqshoy = reqshoy.annotate(fecha=Coalesce('eta', 'etd')).filter(fecha__range = ((now - pd.Timedelta(hours=int(config_ha.valor))),(now + pd.Timedelta(hours=int(config_hd.valor)))))
    totalreqshoy=reqshoy.count()
    #totalreqshoy=0
    #for requerimiento in reqshoy:
        #if  (requerimiento.eta <= (now + pd.Timedelta(hours=int(config_hd.valor))) or requerimiento.eta >= (now - pd.Timedelta(hours=int(config_ha.valor)))):  #verifico que sea el tiempo antes y tiempo despues
            #totalreqshoy=totalreqshoy+1
    #D = [[[0] * len(recursos)] * len(reqshoy)]
    D = []
    S = [ [ 0 for i in range(totalreqshoy) ] for j in range(totalreqshoy) ]
    H = []
    VP = []
    i=0
    k=0
    turnos = Turnos.objects.filter(inicio__year=year,inicio__month=month)
    if len(turnos)==0:
        return JsonResponse({'status_server': 'error', 'message': 'No hay turnos disponibles'})

    #date_format = "%d/%m/%Y %H:%M"

    for requerimiento in reqshoy:
        if requerimiento.eta != '' and requerimiento.etd != '':
            
            if not (pd.notnull(requerimiento.eta) or pd.notna(requerimiento.eta)):
                criterio_antes = requerimiento.etd
                criterio_despues = requerimiento.etd
                rn = ReglasNegocio.objects.get(criterio_antes='ETD',criterio_despues='ETD',id_celula_id=requerimiento.id_celula,id_aerolinea_id=requerimiento.id_aerolinea,id_tipo_servicio_id=requerimiento.id_servicio)
            elif not (pd.notnull(requerimiento.etd) or pd.notna(requerimiento.etd)):
                criterio_antes = requerimiento.eta
                criterio_despues = requerimiento.eta
                rn = ReglasNegocio.objects.get(criterio_antes='ETA',criterio_despues='ETA',id_celula_id=requerimiento.id_celula,id_aerolinea_id=requerimiento.id_aerolinea,id_tipo_servicio_id=requerimiento.id_servicio)
            else:
                criterio_antes = requerimiento.eta
                criterio_despues = requerimiento.etd
                rn = ReglasNegocio.objects.get(criterio_antes='ETA',criterio_despues='ETD',id_celula_id=requerimiento.id_celula,id_aerolinea_id=requerimiento.id_aerolinea,id_tipo_servicio_id=requerimiento.id_servicio)


            if  (criterio_antes <= (now + pd.Timedelta(hours=int(config_hd.valor))) and criterio_despues >= (now - pd.Timedelta(hours=int(config_ha.valor)))):  #verifico que sea el tiempo antes y tiempo despues
                #requerimiento.eta.year == year and requerimiento.eta.month == month and requerimiento.eta.day == day:
                #D = numpy.vstack([D, [[0] * len(recursos)]])
                D.append([0]* len(recursos))
                VP.append([0]* len(turnos))
                for j,recurso in enumerate(recursos):
                    if rn.reglasrecursos_set.filter(tiporecurso_id=recurso.id).exists():
                        D[i][j]=rn.reglasrecursos_set.get(tiporecurso_id=recurso.id).cantidad
                k=0
                for requerimientoB in reqshoy:
                    if requerimientoB.id != requerimiento.id:
                        rnB = ReglasNegocio.objects.get(id_celula_id=requerimientoB.id_celula,id_aerolinea_id=requerimientoB.id_aerolinea)
                        if not (pd.notnull(requerimientoB.eta) or pd.notna(requerimientoB.eta)):
                            criterio_antesB = requerimientoB.etd
                            criterio_despuesB = requerimientoB.etd
                            rnB = ReglasNegocio.objects.get(criterio_antes='ETD',criterio_despues='ETD',id_celula_id=requerimientoB.id_celula,id_aerolinea_id=requerimientoB.id_aerolinea,id_tipo_servicio_id=requerimientoB.id_servicio)
                        elif not (pd.notnull(requerimientoB.etd) or pd.notna(requerimientoB.etd)):
                            criterio_antesB = requerimientoB.eta
                            criterio_despuesB = requerimientoB.eta
                            rnB = ReglasNegocio.objects.get(criterio_antes='ETA',criterio_despues='ETA',id_celula_id=requerimientoB.id_celula,id_aerolinea_id=requerimientoB.id_aerolinea,id_tipo_servicio_id=requerimientoB.id_servicio)
                        else:
                            criterio_antesB = requerimientoB.eta
                            criterio_despuesB = requerimientoB.etd
                            rnB = ReglasNegocio.objects.get(criterio_antes='ETA',criterio_despues='ETD',id_celula_id=requerimientoB.id_celula,id_aerolinea_id=requerimientoB.id_aerolinea,id_tipo_servicio_id=requerimientoB.id_servicio)

                        if( (criterio_antes - pd.Timedelta(minutes=rn.tiempo_antes))<= (criterio_antesB + pd.Timedelta(minutes=rnB.tiempo_despues))
                            and (criterio_despues + pd.Timedelta(minutes=rn.tiempo_despues)) >= (criterio_despuesB - pd.Timedelta(minutes=rnB.tiempo_antes))):
                            S[i][k] = 1
                    k=k+1
                #ahora VP
                minimo = criterio_antes - pd.Timedelta(minutes=rn.tiempo_antes)
                maximo = criterio_despues + pd.Timedelta(minutes=rn.tiempo_despues)
                j=0
                for turno in turnos:
                    #inicio_object = datetime.strptime(turno.inicio, date_format)
                    #inicio_object = timezone.make_aware(inicio_object, timezone.get_current_timezone())
                    #fin_object = datetime.strptime(turno.fin, date_format)
                    #fin_object = timezone.make_aware(fin_object, timezone.get_current_timezone())
                    if minimo >= turno.inicio and maximo <= turno.fin:
                        VP[i][j] = 1
                    j=j+1
                i=i+1
        #ahora H
    j=0
    for turno in turnos:
        # Verificar si la fecha está dentro del día actual
        if  turno.inicio <= (now + pd.Timedelta(hours=int(config_hd.valor))) and turno.fin >= (now + pd.Timedelta(hours=int(config_ha.valor))):  #verifico que sea el tiempo antes y tiempo despues
            at= [0]*len(recursos)
            for i,recurso in enumerate(recursos):
                if recurso.codigo==turno.codigo :
                    at[i]=1
            H.append(at)
            j=j+1
    if(i<1):
        return JsonResponse({'status_server': 'error', 'message': 'No hay requerimientos para la fecha: '+str(year)+"/"+str(month)+"/"+str(day)})
    S = np.array(S)
    H = np.array(H)
    D = np.array(D)
    VP = np.array(VP)
    v = S.shape[0]
    p = H.shape[0]
    c = D.shape[1]

    F = np.array([xp.var(vartype=xp.integer, name = 'F_v'+str(i)+'c'+str(j)) 
                for i in range(v) for j in range(c)]).reshape((v,c))
    cost = np.arange(c) + 1
    cost = cost.reshape((1,len(cost))).repeat(v,axis=0).reshape((v,c))

    X = [xp.var(vartype=xp.binary, name = 'X_v'+str(i)+'p'+str(j)+'c'+str(k))
                if H[j,k] != 0 else 0
                for k in range(c) for i in range(v) for j in range(p)]
    varList = [i for i in X if isinstance(i, xp.var)]
    X = np.array(X).reshape((c,v,p)).transpose(1,2,0)
    A = np.matmul(X.sum(axis=2),H)

    m = xp.problem(name = 'Asignacion_Diaria')
    m.addVariable(varList,F)
    #restringir(m)
    #totalCost = xp.Sum(F[i,j] * cost[i,j] for i in range(v) for j in range(c))
    totalCost = xp.Sum(F*cost)
    m.setObjective(totalCost, sense=xp.minimize)

    m.addConstraint(A[i,j] + F[i,j] == D[i,j] for i in range(v) for j in range(c))

    for vuelo in range(v):
        for vuelo_p in range(v):
            if S[vuelo,vuelo_p] == 1:
                for persona in range(p):
                    for cargo in range(c):
                        if isinstance(X[vuelo,persona,cargo], xp.var) and isinstance(X[vuelo_p,persona,cargo], xp.var):
                            m.addConstraint(X[vuelo,persona,cargo] + X[vuelo_p,persona,cargo] <= 1)
                    
    for vuelo in range(v):
        for persona in range(p):
            if VP[vuelo,persona] == 0:
                for cargo in range(c):
                    if H[persona,cargo] != 0:
                        m.addConstraint(X[vuelo,persona,cargo]==0)
                
    for persona in range(p):
        for cargo in range(c):
            if H[persona,cargo] == 0:
                for vuelo in range(v):
                    if isinstance(X[vuelo,persona,cargo], xp.var):
                        m.addConstraint(X[vuelo,persona,cargo]==0)
                    
    for vuelo in range(v):
        for persona in range(p):
            if isinstance(X[vuelo,persona,cargo], xp.var):
                m.addConstraint(xp.Sum(X[vuelo,persona,cargo] for cargo in range(c))<=1)
                    
    m.setControl('maxtime', 300)
    #m.setControl('outputlog', 0)
    m.setControl('miprelstop', 0.0005)
    m.solve()

    X_sol = m.getSolution(X)
    #F_sol = m.getSolution(F)

    guardaSol(X_sol,reqshoy,turnos,recursos)

    return JsonResponse({'status_server': 'success', 'message': 'Asignación creada correctamente'})
        
    #id_aerolinea=Aerolinea.objects.get(nombre=row['Aerolinea'])
def guardaSol(X,reqshoy,turnos,recursos):
    #requerimientos #personas #cargo
    for i,requerimiento, *rest in enumerate(X):
        for j,persona, *rest in enumerate(requerimiento):
            #if(abs(persona)==1):
                for k,cargo, *rest in enumerate(persona):
                    if(abs(cargo)==1):
                        pantalla, creado = Pantalla.objects.update_or_create(
                            id_requerimiento_id = reqshoy[i].id,
                            id_turno_id = turnos[j].id,
                            id_tiporecurso_id = recursos[k].id,
                        )
    return (True)

def restringir(m):
    utc = zoneinfo.ZoneInfo('UTC')
    now = datetime.datetime.now().replace(tzinfo=utc)
    config_previo = Configuracion.objects.get(nombre='PREVIO_ACTUALIZAR')
    config_ha = Configuracion.objects.get(nombre='horas_antes')
    config_hd = Configuracion.objects.get(nombre='horas_despues')
    x = []
    recursos = TipoRecurso.objects.all()
    asignaciones = Pantalla.objects.all()

    for asignacion in asignaciones:
        personas = []
        cargos = []
        turnos = Turnos.objects.filter(inicio__year=asignacion.created.year,inicio__month=asignacion.created.month)
        requerimiento = Requerimientos.objects.get(id=asignacion.id_requerimiento_id)
        if  (requerimiento.etd <= (now + pd.Timedelta(minutes=int(config_previo.valor)))): 
            j=0
            for turno in turnos:
                # Verificar si la fecha está dentro del día actual
                if  turno.inicio <= (asignacion.created + pd.Timedelta(hours=int(config_hd.valor))) and turno.fin >= (asignacion.created + pd.Timedelta(hours=int(config_ha.valor))):  #verifico que sea el tiempo antes y tiempo despues
                    cargos= [0]*len(recursos)
                    for i,recurso in enumerate(recursos):
                        if recurso.id==asignacion.id_tiporecurso:
                            cargos[i]=1
                personas.append(cargos)
                j=j+1
        x.append(personas)
    RestringirAsignacion(m,x)    
    return (m) 

def traerTurnosApi():
    config_filtrados = Configuracion.objects.get(nombre='MARCACIONESNOTRAER')
    filtrar = config_filtrados.valor
    
    config_url = Configuracion.objects.get(nombre='URL_MARCACIONES')
    URL = config_url.valor
    today = datetime.datetime.today()
    #today = date(2024,1,31)
    config_ha = Configuracion.objects.get(nombre='horas_antes')
    config_hd = Configuracion.objects.get(nombre='horas_despues')
    inicio_desde =  today - pd.Timedelta(hours=int(config_ha.valor))
    inicio_hasta =  today + pd.Timedelta(hours=int(config_hd.valor))
    DATA = {
        "fecha_desde": inicio_desde.strftime("%d/%m/%Y"),
        "fecha_hasta": inicio_hasta.strftime("%d/%m/%Y"),
    }

    response = requests.post(URL,json=DATA)

    if response.status_code == 200:
        respuesta = response.json()
        if respuesta["status"] == True:
            for marcacion in respuesta["marcaciones"]:
                try:
                    if marcacion["nombre"] not in config_filtrados.split(','):
                        existe = Configuracion.objects.filter(nombre='TT_'+marcacion["nombre"]).exists()
                        if existe:
                            config_eqv = Configuracion.objects.get(nombre='TT_'+marcacion["nombre"])
                            marcacion["nombre"] = config_eqv.valor
                        empleado, creado = Turnos.objects.update_or_create(
                            id_turno=marcacion["cod_turno"],
                            defaults={
                                'cedula': marcacion["cedula"],
                                'nombre': marcacion["nombre"],
                                #'inicio': dateutil.parser.parse(marcacion["inicio_turno"]),
                                #'fin': dateutil.parser.parse(marcacion["fin_turno"]),
                                'inicio': timezone.make_aware(dt.strptime(marcacion["inicio_turno"], "%d/%m/%Y %H:%M")),
                                'fin': timezone.make_aware(dt.strptime(marcacion["fin_turno"], "%d/%m/%Y %H:%M")),
                                'cargo': marcacion["cargo"],
                                'codigo': marcacion["cargo"],
                            }
                        )
                except ValueError:
                    print('Campos inconsistentes')

    else:
        print('Error en la solicitud, detalles:', response.text)

def RestringirAsignacion(prob, sol):
    """Función para restringir la asignación de los primeros requerimientos de servicio.
    
    ...
    
    Argumentos clave (keyword args)
    ------------------------------------------------------------------------------------
    prob: xpress.problem
    sol: Array of float64 [#requerimientos, #personas, #cargos]
                           
    Se debe pasar la variable del problema y los requerimientos de servicio que van
    a estar restringidos. La cantidad de requerimientos restringidos dependen del 
    tiempo que se va a respetar la asignación ya realiza. Se debe pasar solo la cantidad
    de requerimientos que van a ser respetados y debe tener el mismo inicio y órden que 
    la variable de asiganción X.
                           
    """
    n_req = sol[0]
    prob.addConstraint(X[:n_req,:,:] == sol)