from django.db import models
from Aerolinea.models import Aerolinea
from TipoServicio.models import TipoServicio
from TipoCelula.models import TipoCelula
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
    aeronave = models.CharField(max_length=20,null=False,blank=False,verbose_name="Material")
    #origen = models.CharField(max_length=20,null=False,blank=False)
    #destino = models.CharField(max_length=20,null=False,blank=False)
    id_celula = models.ForeignKey(TipoCelula, on_delete=models.CASCADE,verbose_name="Tipo Celula",)
    estacion = models.CharField(max_length=200,null=False,blank=False)
    pit = models.CharField(max_length=20,null=False,blank=False)
    servicios = models.ManyToManyField(TipoServicio)
    def save(self, *args, **kwargs):
        self.matricula = self.matricula.upper()
        self.vuelo_llegada = self.vuelo_llegada.upper()
        self.vuelo_salida = self.vuelo_salida.upper()
        self.aeronave = self.aeronave.upper()
        self.estacion = self.estacion.upper()
        if self.pit == str:
            self.pit = self.pit.upper()
        super(Requerimientos, self).save(*args, **kwargs)
    def eta_dia(self):
        return any(time.strptime(self.eta, "%d %b %y"))
    class Meta(AuditModelMixin.Meta):
        pass
        verbose_name = "Requerimiento"
        verbose_name_plural = "Requerimientos"