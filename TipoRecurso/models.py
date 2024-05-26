from django.db import models
from django_audit_fields.models import AuditModelMixin

estados = [
    ("A","Activo"),
    ("I","Inactivo"),
]
# Create your models here.
class TipoRecurso(AuditModelMixin,models.Model):
    id = models.AutoField(primary_key=True)
    codigo = models.CharField(max_length=100,null=False,blank=False, unique=True)
    nombre = models.CharField(max_length=100,null=False,blank=False)
    estado = models.CharField(max_length=1,null=False,blank=False,choices=estados, default=estados[0][0])
    def __str__(self):
        return self.nombre
    class Meta(AuditModelMixin.Meta):
        pass
