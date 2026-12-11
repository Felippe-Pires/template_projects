from django.urls import path

from . import views

app_name = 'pets'

urlpatterns = [
    path('', views.PetListView.as_view(), name='lista'),
    path('novo/', views.PetCreateView.as_view(), name='criar'),
    path('meus/', views.MeusPetsView.as_view(), name='meus_pets'),
    path('<int:pk>/', views.PetDetailView.as_view(), name='detalhe'),
    path('<int:pk>/editar/', views.PetUpdateView.as_view(), name='editar'),
    path('<int:pk>/inativar/', views.PetInativarView.as_view(), name='inativar'),
    path('<int:pk>/reativar/', views.PetReativarView.as_view(), name='reativar'),
]
