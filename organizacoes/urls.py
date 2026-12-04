from django.urls import path

from . import views

app_name = "organizacoes"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("nova/", views.criar, name="criar"),
    path("<int:pk>/editar/", views.editar, name="editar"),
    path("cep/", views.buscar_cep, name="buscar_cep"),
]