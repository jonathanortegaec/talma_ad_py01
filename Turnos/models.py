from django.db import models
from django_audit_fields.models import AuditModelMixin

# Create your models here.
class Turnos(AuditModelMixin,models.Model):
    id = models.AutoField(primary_key=True)
    id_turno = models.CharField(max_length=10,null=False,blank=False)
    cedula = models.CharField(max_length=10,null=False,blank=False)
    nombre = models.CharField(max_length=200,null=True)
    inicio = models.DateTimeField(null=False,blank=False)
    fin = models.DateTimeField(null=False,blank=False)
    cargo = models.CharField(max_length=100,null=False,blank=False)
    codigo = models.CharField(max_length=100,null=True)
    def save(self, *args, **kwargs):
        self.id_turno = self.id_turno.upper()
        self.cargo = self.cargo.upper()
        if self.codigo == str:
            self.codigo = self.codigo.upper()
        super(Turnos, self).save(*args, **kwargs)
    def __str__(self):
        return self.cedula
    class Meta(AuditModelMixin.Meta):
        pass
        verbose_name = 'Turno'
        verbose_name_plural = 'Turnos'