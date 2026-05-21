from django.test import TestCase
from django.urls import reverse
from datetime import date, time

from .models import Cancha, Reserva


def crear_cancha():
    return Cancha.objects.create(
        nombre="Cancha Test",
        descripcion="Cancha de prueba",
        capacidad=12,
    )


class CanchaModeloTest(TestCase):

    def test_str_cancha(self):
        cancha = crear_cancha()
        self.assertEqual(str(cancha), "Cancha Test")

    def test_str_reserva(self):
        cancha = crear_cancha()
        reserva = Reserva.objects.create(
            cancha=cancha,
            nombre_estudiante="Juan Perez",
            fecha=date(2026, 6, 1),
            hora_inicio=time(8, 0),
            hora_fin=time(9, 0),
        )
        self.assertIn("Juan Perez", str(reserva))


class VistasCanchaTest(TestCase):

    def test_home_carga_correctamente(self):
        respuesta = self.client.get("/")
        self.assertEqual(respuesta.status_code, 200)

    def test_lista_canchas_sin_datos(self):
        respuesta = self.client.get(reverse("reservas:index"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "No hay canchas")

    def test_lista_canchas_con_datos(self):
        crear_cancha()
        respuesta = self.client.get(reverse("reservas:index"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Cancha Test")

    def test_editar_cancha(self):
        cancha = crear_cancha()
        respuesta = self.client.post(
            reverse("reservas:editar_cancha", args=[cancha.pk]), {
                "nombre": "Cancha Modificada",
                "descripcion": "Nueva descripcion",
                "capacidad": 15,
            }
        )
        self.assertEqual(respuesta.status_code, 302)
        cancha.refresh_from_db()
        self.assertEqual(cancha.nombre, "Cancha Modificada")


class ReservaValidacionTest(TestCase):

    def setUp(self):
        self.cancha = crear_cancha()

    def test_reserva_exitosa(self):
        respuesta = self.client.post(
            reverse("reservas:reservar", args=[self.cancha.pk]), {
                "nombre_estudiante": "Ana Torres",
                "fecha": "2026-06-01",
                "hora_inicio": "08:00",
                "hora_fin": "09:00",
            }
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(Reserva.objects.count(), 1)

    def test_reserva_con_choque_de_horario(self):
        Reserva.objects.create(
            cancha=self.cancha,
            nombre_estudiante="Ana Torres",
            fecha=date(2026, 6, 1),
            hora_inicio=time(8, 0),
            hora_fin=time(10, 0),
        )
        respuesta = self.client.post(
            reverse("reservas:reservar", args=[self.cancha.pk]), {
                "nombre_estudiante": "Luis Gomez",
                "fecha": "2026-06-01",
                "hora_inicio": "09:00",
                "hora_fin": "11:00",
            }
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Ya existe una reserva")

    def test_cancelar_reserva(self):
        reserva = Reserva.objects.create(
            cancha=self.cancha,
            nombre_estudiante="Carlos Rivera",
            fecha=date(2026, 6, 2),
            hora_inicio=time(10, 0),
            hora_fin=time(11, 0),
        )
        self.client.post(reverse("reservas:cancelar", args=[reserva.pk]))
        reserva.refresh_from_db()
        self.assertEqual(reserva.estado, "cancelada")

    def test_editar_reserva(self):
        reserva = Reserva.objects.create(
            cancha=self.cancha,
            nombre_estudiante="Maria Lopez",
            fecha=date(2026, 6, 3),
            hora_inicio=time(10, 0),
            hora_fin=time(11, 0),
        )
        respuesta = self.client.post(
            reverse("reservas:editar", args=[reserva.pk]), {
                "nombre_estudiante": "Maria Lopez Editada",
                "fecha": "2026-06-03",
                "hora_inicio": "12:00",
                "hora_fin": "13:00",
            }
        )
        self.assertEqual(respuesta.status_code, 302)
        reserva.refresh_from_db()
        self.assertEqual(reserva.nombre_estudiante, "Maria Lopez Editada")