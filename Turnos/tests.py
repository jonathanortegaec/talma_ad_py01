from django.test import TestCase
import pytest
from Turnos.models import Turnos
# Create your tests here.
def test_turno_creation(db):
    turno, creado = Turnos.objects.update_or_create(
            id_turno='A1113',
            cedula= '172577786',
            inicio= '2024-09-07 10:10',
            fin= '2024-09-07 10:10',
            cargo= 'ejemplo',
            codigo= 'ejemplo'
    )
    assert turno.cedula == '172577786'