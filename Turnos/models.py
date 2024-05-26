from django.db import models
from django_audit_fields.models import AuditModelMixin

# Create your models here.
class Turnos(AuditModelMixin,models.Model):
    id = models.AutoField(primary_key=True)
    id_turno = models.CharField(max_length=10,null=False,blank=False)
    cedula = models.CharField(max_length=10,null=False,blank=False)
    inicio = models.CharField(max_length=20,null=False,blank=False)
    fin = models.CharField(max_length=20,null=False,blank=False)
    cargo = models.CharField(max_length=100)
    codigo = models.CharField(max_length=5,null=False,blank=False)
    def __str__(self):
        return self.cedula
    class Meta(AuditModelMixin.Meta):
        pass