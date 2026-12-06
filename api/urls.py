from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import auth_views, dashboard, views, views_extra

router = DefaultRouter()
router.register("animais", views.AnimalViewSet, basename="animal")
router.register("registros-saude", views.RegistroSaudeViewSet, basename="registro-saude")
router.register("petcare", views.RegistroSaudeViewSet, basename="petcare")
router.register("organizacoes", views.OrganizacaoViewSet, basename="organizacao")
router.register("ajudapet/estoque", views_extra.EstoqueViewSet, basename="estoque")
router.register("ajudapet/doacoes", views_extra.DoacaoViewSet, basename="doacao")
router.register("ajudapet/movimentacoes", views_extra.MovimentacaoViewSet, basename="movimentacao")
router.register("ajudapet/doadores", views_extra.DoadorViewSet, basename="doador")
router.register("voluntpet/tarefas", views_extra.TarefaViewSet, basename="tarefa")
router.register("voluntpet", views_extra.VoluntarioViewSet, basename="voluntario")
router.register("lares-temporarios", views_extra.AcolhedorViewSet, basename="lar-temporario")
router.register("acolhimentos", views_extra.AcolhimentoViewSet, basename="acolhimento")

urlpatterns = [
    path("cep/<str:cep>/", views.buscar_cep, name="cep"),
    path("auth/login/", auth_views.login, name="api-login"),
    path("auth/logout/", auth_views.logout, name="api-logout"),
    path("auth/me/", auth_views.me, name="api-me"),
    path("dashboard/resumo/", dashboard.resumo, name="api-dashboard"),
    path("", include(router.urls)),
]