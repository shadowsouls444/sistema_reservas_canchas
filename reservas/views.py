from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views import generic

from .models import Cancha, Reserva

def home(request):
    return render(request, "reservas/home.html")

class IndexView(generic.ListView):
    template_name = "reservas/index.html"
    context_object_name = "lista_canchas"

    def get_queryset(self):
        """Retorna todas las canchas disponibles."""
        return Cancha.objects.order_by("nombre")


class DetailView(generic.DetailView):
    model = Cancha
    template_name = "reservas/detalle_cancha.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["reservas"] = Reserva.objects.filter(
            cancha=self.object, estado="activa"
        ).order_by("fecha", "hora_inicio")
        return contexto


class ResultsView(generic.DetailView):
    model = Reserva
    template_name = "reservas/detalle_reserva.html"


def reservar(request, cancha_id):
    cancha = get_object_or_404(Cancha, pk=cancha_id)
    try:
        nombre = request.POST["nombre_estudiante"]
        fecha = request.POST["fecha"]
        hora_inicio = request.POST["hora_inicio"]
        hora_fin = request.POST["hora_fin"]

        from datetime import date
        if fecha < str(date.today()):
            return render(request, "reservas/detalle_cancha.html", {
                "cancha": cancha,
                "reservas": Reserva.objects.filter(cancha=cancha, estado="activa"),
                "error_message": "No puedes reservar en una fecha anterior a hoy.",
            })

        if hora_fin <= hora_inicio:
            return render(request, "reservas/detalle_cancha.html", {
                "cancha": cancha,
                "reservas": Reserva.objects.filter(cancha=cancha, estado="activa"),
                "error_message": "La hora de fin debe ser mayor a la hora de inicio.",
            })

        reservas_existentes = Reserva.objects.filter(
            cancha=cancha, fecha=fecha, estado="activa"
        )
        for r in reservas_existentes:
            if hora_inicio < str(r.hora_fin) and hora_fin > str(r.hora_inicio):
                return render(request, "reservas/detalle_cancha.html", {
                    "cancha": cancha,
                    "reservas": Reserva.objects.filter(cancha=cancha, estado="activa"),
                    "error_message": f"Ya existe una reserva de {r.hora_inicio} a {r.hora_fin}. Elige otro horario.",
                })

    except KeyError:
        return render(request, "reservas/detalle_cancha.html", {
            "cancha": cancha,
            "reservas": Reserva.objects.filter(cancha=cancha, estado="activa"),
            "error_message": "Debes completar todos los campos.",
        })
    else:
        nueva_reserva = Reserva.objects.create(
            cancha=cancha,
            nombre_estudiante=nombre,
            fecha=fecha,
            hora_inicio=hora_inicio,
            hora_fin=hora_fin,
        )

        return HttpResponseRedirect(reverse("reservas:detalle_reserva", args=(nueva_reserva.id,)))


def cancelar(request, reserva_id):
    reserva = get_object_or_404(Reserva, pk=reserva_id)
    reserva.estado = "cancelada"
    reserva.save()
    return HttpResponseRedirect(reverse("reservas:index"))

def editar(request, reserva_id):
    reserva = get_object_or_404(Reserva, pk=reserva_id)
    if request.method == "POST":
        try:
            nombre = request.POST["nombre_estudiante"]
            fecha = request.POST["fecha"]
            hora_inicio = request.POST["hora_inicio"]
            hora_fin = request.POST["hora_fin"]

            # Validar que hora_fin sea mayor a hora_inicio
            if hora_fin <= hora_inicio:
                return render(request, "reservas/editar_reserva.html", {
                    "reserva": reserva,
                    "error_message": "La hora de fin debe ser mayor a la hora de inicio.",
                })


            reservas_existentes = Reserva.objects.filter(
                cancha=reserva.cancha, fecha=fecha, estado="activa"
            ).exclude(pk=reserva_id)

            for r in reservas_existentes:
                if hora_inicio < str(r.hora_fin) and hora_fin > str(r.hora_inicio):
                    return render(request, "reservas/editar_reserva.html", {
                        "reserva": reserva,
                        "error_message": f"Ya existe una reserva de {r.hora_inicio} a {r.hora_fin}. Elige otro horario.",
                    })

        except KeyError:
            return render(request, "reservas/editar_reserva.html", {
                "reserva": reserva,
                "error_message": "Debes completar todos los campos.",
            })
        else:
            reserva.nombre_estudiante = nombre
            reserva.fecha = fecha
            reserva.hora_inicio = hora_inicio
            reserva.hora_fin = hora_fin
            reserva.save()
            return HttpResponseRedirect(reverse("reservas:detalle_reserva", args=(reserva.id,)))
    else:
        return render(request, "reservas/editar_reserva.html", {"reserva": reserva})

def editar_cancha(request, cancha_id):
    cancha = get_object_or_404(Cancha, pk=cancha_id)
    if request.method == "POST":
        try:
            nombre = request.POST["nombre"]
            descripcion = request.POST["descripcion"]
            capacidad = request.POST["capacidad"]
        except KeyError:
            return render(request, "reservas/editar_cancha.html", {
                "cancha": cancha,
                "error_message": "Debes completar todos los campos.",
            })
        else:
            cancha.nombre = nombre
            cancha.descripcion = descripcion
            cancha.capacidad = capacidad
            cancha.save()
            return HttpResponseRedirect(reverse("reservas:detalle_cancha", args=(cancha.id,)))
    else:
        return render(request, "reservas/editar_cancha.html", {"cancha": cancha})