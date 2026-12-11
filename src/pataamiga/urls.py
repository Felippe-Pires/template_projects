"""
Rotas principais do PataAmiga.

As páginas de erro não precisam de rota: o Django usa sozinho os templates
403.html, 404.html e 500.html (quando DEBUG=False).
A API REST fica em /api/v1/ (documentação Swagger em /api/v1/docs/).
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

from . import views

admin.site.site_header = 'PataAmiga · Administração'
admin.site.site_title = 'PataAmiga'
admin.site.index_title = 'Gestão da plataforma'

urlpatterns = [
    path('', views.home, name='home'),
    path('pets/', include('pets.urls')),
    path('adocoes/', include('adocoes.urls')),
    path('contas/', include('usuarios.urls')),
    path('admin/', admin.site.urls),
    path('api/v1/', include('api.urls')),
]

# Em desenvolvimento (ou com SERVE_MEDIA=True) o próprio Django serve as fotos enviadas
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif settings.SERVE_MEDIA:
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    ]
