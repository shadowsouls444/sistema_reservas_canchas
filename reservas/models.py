from django.db import models

ESTADOS = [
    ("activa", "Activa"),
    ("cancelada", "Cancelada"),
]

class Cancha(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=200, default="")
    capacidad = models.IntegerField(default=12)

    def __str__(self):
        return self.nombre


class Reserva(models.Model):
    cancha = models.ForeignKey(Cancha, on_delete=models.CASCADE)
    nombre_estudiante = models.CharField(max_length=100)
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    estado = models.CharField(max_length=10, choices=ESTADOS, default="activa")

    def __str__(self):
        return f"{self.nombre_estudiante} - {self.cancha} el {self.fecha}"