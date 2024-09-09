from Configuracion.models import Configuracion
from django.contrib.admin import AdminSite
from django.template.response import TemplateResponse

class MyAdminSite(AdminSite):

    def each_context(self, request):
        context = super().each_context(request)
        estado = Configuracion.objects.get(nombre="ESTADO") 
        context = super(MyAdminSite, self).each_context(request)
        context['estado'] = estado
        return context

admin_site = MyAdminSite()