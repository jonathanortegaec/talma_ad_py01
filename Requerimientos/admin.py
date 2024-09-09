from django.contrib import admin

from .models import Requerimientos
from project_core.sites import admin_site  # Importa el admin_site personalizado


# Register your models here.
class RequerimientosAdmin(admin.ModelAdmin):
    list_display = ['id_aerolinea','matricula','id_celula','eta','etd','pit','modified']
    def get_fields(self, request, obj=None):
        fields = super().get_fields(request, obj)
        fields.remove("created")
        fields.remove("modified")
        fields.remove("user_created")
        fields.remove("user_modified")
        fields.remove("hostname_created")
        fields.remove("device_created")
        fields.remove("hostname_modified")
        fields.remove("device_modified")
        fields.remove("locale_created")
        fields.remove("locale_modified")
        return fields
    
#admin.site.register(Requerimientos,RequerimientosAdmin)
# Registra tu modelo con el sitio de administración personalizado
admin_site.register(Requerimientos,RequerimientosAdmin)
admin.site.register(Requerimientos,RequerimientosAdmin)