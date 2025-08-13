from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class ParqueaderoPrivado(models.Model):
    user = models.OneToOneField('auth.User', on_delete=models.CASCADE, null=True, blank=True)
    nombre_parqueadero = models.CharField(max_length=100)
    nit = models.CharField(max_length=20, unique=True)
    direccion = models.CharField(max_length=200)
    ciudad = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20)
    latitud = models.CharField(max_length=50)
    longitud = models.CharField(max_length=50)
    password = models.CharField(max_length=128)  # Nuevo campo de contraseña
    fecha_registro = models.DateTimeField(auto_now_add=True)
    imagen = models.ImageField(upload_to='parqueaderos/', null=True, blank=True)
    tarifa_hora = models.PositiveIntegerField(default=0, verbose_name='Tarifa por hora')
    cupos_disponibles = models.PositiveIntegerField(default=0, verbose_name='Cupos disponibles')

    def __str__(self):
        return self.nombre_parqueadero

class Reserva(models.Model):
    TIPO_VEHICULO_CHOICES = [
        ('carro', 'Carro'),
        ('moto', 'Moto'),
        ('bicicleta', 'Bicicleta'),
    ]

    parqueadero = models.ForeignKey('ParqueaderoPrivado', on_delete=models.CASCADE)
    nombre_usuario = models.CharField(max_length=100)
    placa = models.CharField(max_length=20)
    tipo_vehiculo = models.CharField(max_length=20, choices=TIPO_VEHICULO_CHOICES, default='carro')
    hora_reserva = models.TimeField(default="12:00")
    fecha_reserva = models.DateTimeField(auto_now_add=True)
    atendido = models.BooleanField(default=False)

    def __str__(self):
        return f"Reserva de {self.nombre_usuario} en {self.parqueadero.nombre_parqueadero} ({self.placa})"

class Opinion(models.Model):
    parqueadero = models.ForeignKey(ParqueaderoPrivado, on_delete=models.CASCADE, related_name='opiniones')
    usuario = models.CharField(max_length=100)
    comentario = models.TextField(blank=True)
    calificacion = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Opinión de {self.usuario} ({self.calificacion}★) en {self.parqueadero.nombre_parqueadero}"
