from django.db import models
from Turnos.models import Turnos
from TipoRecurso.models import TipoRecurso
from Requerimientos.models import Requerimientos
from django_audit_fields.models import AuditModelMixin
estados = [
    ("A","ACTUALIZADO"),
    ("D","DESACTUALIZADO"),
]
# Create your models here.
class Pantalla(AuditModelMixin,models.Model):
    id = models.AutoField(primary_key=True)
    id_turno = models.ForeignKey(Turnos, on_delete=models.CASCADE,verbose_name="Turno")
    id_tiporecurso = models.ForeignKey(TipoRecurso, on_delete=models.CASCADE,verbose_name="TipoRecurso")
    id_requerimiento = models.ForeignKey(Requerimientos, on_delete=models.CASCADE,verbose_name="Requerimientos")
    estado = models.CharField(max_length=1,null=False,blank=False,choices=estados, default=estados[0][0])
    class Meta(AuditModelMixin.Meta):
        pass