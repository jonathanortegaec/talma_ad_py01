from django.contrib import admin
from .models import Turnos

# Register your models here.
class TurnoAdmin(admin.ModelAdmin):
    list_display = ['id_turno','cedula','inicio','fin','cargo','modified']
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
    
admin.site.register(Turnos,TurnoAdmin)