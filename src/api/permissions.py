from rest_framework.permissions import BasePermission


class IsAdotante(BasePermission):
    """Só contas do tipo Adotante podem enviar pedidos de adoção."""

    message = 'Apenas usuários do tipo Adotante podem enviar pedidos de adoção.'

    def has_permission(self, request, view):
        usuario = request.user
        return bool(usuario and usuario.is_authenticated and usuario.is_adotante)
