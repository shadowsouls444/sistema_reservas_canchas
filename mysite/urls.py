from django.contrib import admin
from django.urls import include, path
from reservas import views

urlpatterns = [
    path("", views.home, name="home"),
    path("reservas/", include("reservas.urls")),
    path("admin/", admin.site.urls),
]