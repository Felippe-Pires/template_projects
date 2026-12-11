from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, UpdateView

from pataamiga.integracoes import ErroApiExterna, buscar_endereco_por_cep, limpar_cep

from .forms import AlterarSenhaForm, CadastroForm, PerfilForm
from .models import Usuario


class CadastroView(CreateView):
    form_class = CadastroForm
    template_name = 'usuarios/cadastro.html'

    def dispatch(self, request, *args, **kwargs):
        # Quem já está logado não precisa de outra conta
        if request.user.is_authenticated:
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)

    def get_initial(self):
        # O botão "Sou uma ONG" da home manda ?tipo=ONG_ADMIN
        initial = super().get_initial()
        tipo = self.request.GET.get('tipo')
        if tipo in Usuario.TipoUsuario.values:
            initial['tipo_usuario'] = tipo
        return initial

    def form_valid(self, form):
        resposta = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, f'Conta criada! Bem-vindo(a) ao PataAmiga, {self.object.get_short_name()}.')
        return resposta

    def get_success_url(self):
        if self.object.is_ong:
            return reverse('pets:meus_pets')
        return reverse('pets:lista')


class PerfilView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = PerfilForm
    template_name = 'usuarios/perfil.html'
    success_url = reverse_lazy('usuarios:perfil')
    success_message = 'Seus dados foram atualizados.'

    def get_object(self, queryset=None):
        # Busca uma cópia: se o form tiver erro, o menu não mostra o nome digitado
        return Usuario.objects.get(pk=self.request.user.pk)


class AlterarSenhaView(SuccessMessageMixin, auth_views.PasswordChangeView):
    form_class = AlterarSenhaForm
    template_name = 'usuarios/alterar_senha.html'
    success_url = reverse_lazy('usuarios:perfil')
    success_message = 'Senha alterada com sucesso.'


def consultar_cep(request, cep):
    """
    Proxy do ViaCEP para o formulário de endereço (o navegador chama a nossa
    rota, e é o servidor que fala com a API externa, com timeout e cache).
    Responde 200 com o endereço, 400 (CEP inválido), 404 (não existe) ou 503 (ViaCEP fora do ar).
    """
    if not limpar_cep(cep):
        return JsonResponse({'erro': 'CEP inválido.'}, status=400)
    try:
        endereco = buscar_endereco_por_cep(cep)
    except ErroApiExterna:
        return JsonResponse({'erro': 'Serviço de CEP indisponível. Preencha o endereço manualmente.'}, status=503)
    if endereco is None:
        return JsonResponse({'erro': 'CEP não encontrado.'}, status=404)
    return JsonResponse(endereco)
