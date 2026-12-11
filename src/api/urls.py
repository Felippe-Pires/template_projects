from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views

app_name = 'api'

router = DefaultRouter()
router.register('animais', views.AnimalViewSet, basename='animal')
router.register('pedidos-adocao', views.PedidoAdocaoViewSet, basename='pedido-adocao')

urlpatterns = [
    # Autenticação JWT (o login é por e-mail: {"email": "...", "password": "..."})
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    # Documentação (OpenAPI / Swagger)
    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    path('docs/', SpectacularSwaggerView.as_view(url_name='api:schema'), name='docs'),
    path('redoc/', SpectacularRedocView.as_view(url_name='api:schema'), name='redoc'),
    *router.urls,
]
