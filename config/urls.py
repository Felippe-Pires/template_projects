from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from django.conf import settings
from django.urls import re_path
from django.views.generic import RedirectView
from django.views.static import serve

from contas.views import home

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("animais/", include("animais.urls")),
    path("organizacoes/", include("organizacoes.urls")),
    path("petcare/", include("petcare.urls")),
    path("relatorios/", include("relatorios.urls")),
    path("ajudapet/", include("ajudapet.urls")),

    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger"),
    path("api/", include("api.urls")),
    re_path(r"^app/$", RedirectView.as_view(url="/app/pages/login.html")),
    re_path(r"^app/(?P<path>.*)$", serve, {"document_root": settings.BASE_DIR / "frontend"})
]