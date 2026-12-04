from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("animais", views.AnimalViewSet, basename="animal")
router.register("registros-saude", views.RegistroSaudeViewSet, basename="registro-saude")
router.register("organizacoes", views.OrganizacaoViewSet, basename="organizacao")

urlpatterns = [
    path("cep/<str:cep>/", views.buscar_cep, name="cep"),
    path("", include(router.urls)),
]