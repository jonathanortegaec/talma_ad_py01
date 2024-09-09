from django.db import models
from Aerolinea.models import Aerolinea
from TipoServicio.models import TipoServicio
from TipoCelula.models import TipoCelula
from django_audit_fields.models import AuditModelMixin
from Configuracion.models import Configuracion
import time
estados = [
    ("A","Activo"),
    ("I","Inactivo"),
]
# Create your models here.
class Requerimientos(AuditModelMixin,models.Model):
    id = models.AutoField(primary_key=True)
    id_aerolinea = models.ForeignKey(Aerolinea, on_delete=models.CASCADE,verbose_name="Aerolínea",)
    matricula = models.CharField(max_length=20,null=False,blank=False,verbose_name="Matrícula",)
    vuelo_llegada = models.CharField(max_length=20,null=True,blank=True)
    vuelo_salida = models.CharField(max_length=20,null=True,blank=True)
    eta = models.DateTimeField(null=True,blank=True,verbose_name="ETA")
    etd = models.DateTimeField(null=True,blank=True,verbose_name="ETD")
    aeronave = models.CharField(max_length=20,null=False,blank=False,verbose_name="Material")
    #origen = models.CharField(max_length=20,null=False,blank=False)
    #destino = models.CharField(max_length=20,null=False,blank=False)
    id_celula = models.ForeignKey(TipoCelula, on_delete=models.CASCADE,verbose_name="Tipo Célula",)
    estacion = models.CharField(max_length=200,null=False,blank=False,verbose_name="Estación")
    pit = models.CharField(max_length=20,null=False,blank=False)
    #servicios = models.ManyToManyField(TipoServicio)
    id_servicio = models.ForeignKey(TipoServicio, on_delete=models.CASCADE,verbose_name="Tipo Servicio",)
    def save(self, *args, **kwargs):
        config = Configuracion.objects.get(nombre="ESTADO")
        config.valor = "DESACTUALIZADA"
        config.save()
        if self.matricula == str:
            self.matricula = self.matricula.upper()
        if self.vuelo_llegada == str:
            self.vuelo_llegada = self.vuelo_llegada.upper()
        if self.vuelo_salida == str:
            self.vuelo_salida = self.vuelo_salida.upper()
        if self.aeronave == str:
            self.aeronave = self.aeronave.upper()
        if self.estacion == str:
            self.estacion = self.estacion.upper()
        super(Requerimientos, self).save(*args, **kwargs)
    def eta_dia(self):
        return any(time.strptime(self.eta, "%d %b %y"))
    class Meta(AuditModelMixin.Meta):
        pass
        verbose_name = "Requerimiento"
        verbose_name_plural = "Requerimientos"