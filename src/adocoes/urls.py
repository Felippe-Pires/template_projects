from django.urls import path

from . import views

app_name = 'adocoes'

urlpatterns = [
    # Adotante
    path('solicitar/<int:pet_pk>/', views.SolicitarAdocaoView.as_view(), name='solicitar'),
    path('minhas/', views.MinhasSolicitacoesView.as_view(), name='minhas'),
    path('<int:pk>/cancelar/', views.CancelarSolicitacaoView.as_view(), name='cancelar'),
    # ONG
    path('recebidas/', views.SolicitacoesRecebidasView.as_view(), name='recebidas'),
    path('<int:pk>/responder/', views.ResponderSolicitacaoView.as_view(), name='responder'),
    path('relatorio/', views.RelatorioView.as_view(), name='relatorio'),
    path('relatorio/csv/', views.RelatorioCsvView.as_view(), name='relatorio_csv'),
    # Os dois perfis
    path('<int:pk>/', views.SolicitacaoDetailView.as_view(), name='detalhe'),
]
