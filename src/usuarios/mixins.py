"""
Controle de acesso por perfil (RBAC) usado nas views do site.

- visitante sem login: vai para a tela de login (e volta depois de entrar);
- usuário logado com o perfil errado: recebe 403 (templates/403.html).
"""
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class OngRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_ong


class AdotanteRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_adotante
