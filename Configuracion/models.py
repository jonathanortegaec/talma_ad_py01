from django.db import models
from django_audit_fields.models import AuditModelMixin

# Create your models here.
class Configuracion(AuditModelMixin,models.Model):
    nombre = models.CharField(max_length=100,null=False,blank=False)
    valor = models.CharField(max_length=1500,null=False,blank=False)
    def save(self, *args, **kwargs):
        self.nombre = self.nombre.upper()
        super(Configuracion, self).save(*args, **kwargs)
    class Meta(AuditModelMixin.Meta):
        pass
        verbose_name = 'Configuración'
        verbose_name_plural = 'Configuraciones'