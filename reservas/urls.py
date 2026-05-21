from django.urls import path
from . import views

app_name = "reservas"

urlpatterns = [
    path("", views.IndexView.as_view(), name="index"),
    path("<int:pk>/", views.DetailView.as_view(), name="detalle_cancha"),
    path("<int:pk>/detalle/", views.ResultsView.as_view(), name="detalle_reserva"),
    path("<int:cancha_id>/reservar/", views.reservar, name="reservar"),
    path("<int:reserva_id>/cancelar/", views.cancelar, name="cancelar"),
    path("<int:reserva_id>/editar/", views.editar, name="editar"),
    path("<int:cancha_id>/editar_cancha/", views.editar_cancha, name="editar_cancha"),
]