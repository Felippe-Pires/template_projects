from django.urls import path

from . import views

app_name = "ajudapet"

urlpatterns = [
    path("", views.produtos, name="produtos"),
    path("produtos/novo/", views.produto_criar, name="produto_criar"),
    path("doadores/", views.doadores, name="doadores"),
    path("doadores/novo/", views.doador_criar, name="doador_criar"),
    path("movimentacoes/", views.movimentacoes, name="movimentacoes"),
    path("movimentacoes/nova/", views.movimentacao_criar, name="movimentacao_criar"),
]