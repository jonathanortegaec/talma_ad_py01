from django.shortcuts import render
from datetime import date

def inicio(request):
    args = {'time' : date.today()}
    return render(request, 'Pantalla/talma.html', args)
