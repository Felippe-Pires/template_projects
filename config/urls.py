from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import RedirectView
from django.views.static import serve
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", RedirectView.as_view(url="/app/pages/login.html")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger"),
    path("api/", include("api.urls")),
    re_path(r"^app/$", RedirectView.as_view(url="/app/pages/login.html")),
    re_path(r"^app/(?P<path>.*)$", serve, {"document_root": settings.BASE_DIR / "frontend"}),
]