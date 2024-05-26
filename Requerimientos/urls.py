from django.urls import path
from . import views

urlpatterns = [   
    path('/requerimientos-subir-data-xlsx', views.requerimientos_cargar_archivo, name="requerimientos_cargar_archivo"),
    path('/requerimientos-formulario-masiva',
         views.requerimientos_view_form_carga_masiva, name="requerimientos_view_form_carga_masiva"),
    path('/requerimientos-asignacion-diaria', views.requerimientos_asignacion_diaria, name="requerimientos_asignacion_diaria"),
    path('/requerimientos-formulario-asignacion-diaria',
         views.requerimientos_view_form_asignacion_diaria, name="requerimientos_view_form_asignacion_diaria"),

]