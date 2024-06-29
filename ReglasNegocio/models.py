from django.db import models
from Aerolinea.models import Aerolinea
from TipoServicio.models import TipoServicio
from TipoRecurso.models import TipoRecurso
from django_audit_fields.models import AuditModelMixin

estados = [
    ("A","Activo"),
    ("I","Inactivo"),
]
# Create your models here.
class ReglasNegocio(AuditModelMixin,models.Model):
    id = models.AutoField(primary_key=True)
    id_aerolinea = models.ForeignKey(Aerolinea, on_delete=models.CASCADE,verbose_name="Aerolínea",)
    origen = models.CharField(max_length=200,null=False,blank=False)
    destino = models.CharField(max_length=200,null=False,blank=False)
    estacion = models.CharField(max_length=200,null=False,blank=False)
    id_tipo_servicio = models.ForeignKey(TipoServicio, on_delete=models.CASCADE,verbose_name="Tipo de servicio")
    tiempo_antes = models.SmallIntegerField()
    tiempo_despues = models.SmallIntegerField()
    recursos = models.ManyToManyField(TipoRecurso, through='ReglasRecursos',blank=False)
    estado = models.CharField(max_length=1,null=False,blank=False,choices=estados, default=estados[0][0])
    def save(self, *args, **kwargs):
        self.origen = self.origen.upper()
        self.destino = self.destino.upper()
        self.estacion = self.estacion.upper()
        super(ReglasNegocio, self).save(*args, **kwargs)
    class Meta(AuditModelMixin.Meta):
        pass

class ReglasRecursos(models.Model):
    reglasnegocio_id = models.ForeignKey(ReglasNegocio, on_delete=models.CASCADE)
    tiporecurso_id = models.ForeignKey(TipoRecurso, on_delete=models.CASCADE)
    cantidad = models.SmallIntegerField(default=1)
    class Meta:
        verbose_name = 'Recurso'
        verbose_name_plural = 'Recursos'