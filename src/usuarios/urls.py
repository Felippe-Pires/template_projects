from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import LoginForm

app_name = 'usuarios'

urlpatterns = [
    path('cadastro/', views.CadastroView.as_view(), name='cadastro'),
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='usuarios/login.html',
            authentication_form=LoginForm,
            redirect_authenticated_user=True,
        ),
        name='login',
    ),
    # No Django 5 o logout só aceita POST (o botão "Sair" do menu é um formulário)
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('cep/<str:cep>/', views.consultar_cep, name='cep'),
    path('perfil/', views.PerfilView.as_view(), name='perfil'),
    path('senha/', views.AlterarSenhaView.as_view(), name='alterar_senha'),
]
