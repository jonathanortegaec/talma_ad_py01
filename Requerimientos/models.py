from django.db import models
from Aerolinea.models import Aerolinea
from TipoServicio.models import TipoServicio
from ReglasNegocio.models import ReglasNegocio
from django_audit_fields.models import AuditModelMixin
import time
estados = [
    ("A","Activo"),
    ("I","Inactivo"),
]
# Create your models here.
class Requerimientos(AuditModelMixin,models.Model):
    id = models.AutoField(primary_key=True)
    id_aerolinea = models.ForeignKey(Aerolinea, on_delete=models.CASCADE,verbose_name="Aerolínea",)
    matricula = models.CharField(max_length=20,null=False,blank=False)
    vuelo_llegada = models.CharField(max_length=20,null=False,blank=False)
    vuelo_salida = models.CharField(max_length=20,null=False,blank=False)
    eta = models.DateTimeField(null=False,blank=False)
    etd = models.DateTimeField(null=False,blank=False)
    aeronave = models.CharField(max_length=20,null=False,blank=False)
    origen = models.CharField(max_length=20,null=False,blank=False)
    destino = models.CharField(max_length=20,null=False,blank=False)
    estacion = models.CharField(max_length=200,null=False,blank=False)
    pit = models.CharField(max_length=20,null=False,blank=False)
    servicios = models.ManyToManyField(TipoServicio)
    def eta_dia(self):
        return any(time.strptime(self.eta, "%d %b %y"))
    class Meta(AuditModelMixin.Meta):
        pass