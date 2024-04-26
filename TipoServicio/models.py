from django.db import models
estados = [
    ("A","Activo"),
    ("I","Inactivo"),
]
# Create your models here.
class TipoServicio(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    estado = models.CharField(max_length=1,null=False,blank=False,choices=estados)
    created_by = models.SmallIntegerField()
    updated_by = models.SmallIntegerField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()