from django.db import models
from Aerolinea.models import Aerolinea
from TipoServicio.models import TipoServicio
from TipoRecurso.models import TipoRecurso
from TipoCelula.models import TipoCelula
from django_audit_fields.models import AuditModelMixin

estados = [
    ("A","Activo"),
    ("I","Inactivo"),
]
criterio = [
    ("ETA","ETA"),
    ("ETD","ETD"),
]
estacion = [
    ("UIO","UIO"),
    ("GYE","GYE"),
]
# Create your models here.
class ReglasNegocio(AuditModelMixin,models.Model):
    id = models.AutoField(primary_key=True)
    id_aerolinea = models.ForeignKey(Aerolinea, on_delete=models.CASCADE,verbose_name="Aerolínea",)
    id_celula = models.ForeignKey(TipoCelula, on_delete=models.CASCADE,verbose_name="Tipo Célula",)
    estacion = models.CharField(max_length=200,null=False,blank=False,choices=estacion, default=estacion[0],verbose_name="Estación")
    id_tipo_servicio = models.ForeignKey(TipoServicio, on_delete=models.CASCADE,verbose_name="Tipo de servicio")
    tiempo_antes = models.SmallIntegerField()
    criterio_antes = models.CharField(max_length=3,null=False,blank=False,choices=criterio, default=criterio[0][0])
    tiempo_despues = models.SmallIntegerField(verbose_name="Tiempo después")
    criterio_despues = models.CharField(max_length=3,null=False,blank=False,choices=criterio, default=criterio[1][0],verbose_name="Criterio después")
    recursos = models.ManyToManyField(TipoRecurso, through='ReglasRecursos',blank=False)
    estado = models.CharField(max_length=1,null=False,blank=False,choices=estados, default=estados[0][0])
    def save(self, *args, **kwargs):
        self.estacion = self.estacion.upper()
        super(ReglasNegocio, self).save(*args, **kwargs)
    class Meta(AuditModelMixin.Meta):
        verbose_name = 'Regla de Negocio'
        verbose_name_plural = 'Reglas de Negocio'
        pass

class ReglasRecursos(models.Model):
    reglasnegocio_id = models.ForeignKey(ReglasNegocio, on_delete=models.CASCADE)
    tiporecurso_id = models.ForeignKey(TipoRecurso, on_delete=models.CASCADE)
    cantidad = models.SmallIntegerField(default=1)
    class Meta:
        verbose_name = 'Recurso'
        verbose_name_plural = 'Recursos'