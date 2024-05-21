from django.urls import path
from . import views

urlpatterns = [   
    path('/turnos-subir-data-xlsx', views.turnos_cargar_archivo, name="turnos_cargar_archivo"),
    path('/turnos-formulario-masiva',
         views.turnos_view_form_carga_masiva, name="turnos_view_form_carga_masiva"),

]