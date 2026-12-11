# Controle de acesso (RBAC) e rotas do site

O PataAmiga tem três tipos de visitante: **visitante** (sem login), **Adotante** e **ONG**. O perfil fica no campo `tipo_usuario` do model `Usuario`, e as views usam dois mixins de [`src/usuarios/mixins.py`](../../src/usuarios/mixins.py):

- `AdotanteRequiredMixin`: exige login e perfil `ADOTANTE`;
- `OngRequiredMixin`: exige login e perfil `ONG_ADMIN`.

Quem não está logado vai para a tela de login (e volta para a página que queria depois de entrar). Quem está logado com o perfil errado recebe **403** (`templates/403.html`).

## Matriz de permissões

| Rota | Tela / ação | Visitante | Adotante | ONG |
| --- | --- | :---: | :---: | :---: |
| `/` | Página inicial | ✅ | ✅ | ✅ |
| `/pets/` | Busca com filtros e paginação | ✅ | ✅ | ✅ |
| `/pets/<id>/` | Detalhe do pet | ✅ | ✅ | ✅ (\*) |
| `/pets/novo/` | Cadastrar pet | login | 403 | ✅ |
| `/pets/meus/` | Pets da ONG (inclui inativos) | login | 403 | ✅ |
| `/pets/<id>/editar/` | Editar pet | login | 403 | só a dona |
| `/pets/<id>/inativar/` | Tirar da vitrine (exclusão lógica) | login | 403 | só a dona |
| `/pets/<id>/reativar/` | Reativar (só POST) | login | 403 | só a dona |
| `/adocoes/solicitar/<id>/` | Enviar solicitação | login | ✅ | 403 |
| `/adocoes/minhas/` | Acompanhar minhas solicitações | login | ✅ | 403 |
| `/adocoes/<id>/cancelar/` | Cancelar pedido pendente (só POST) | login | só o autor | 403 |
| `/adocoes/recebidas/` | Solicitações recebidas | login | 403 | ✅ |
| `/adocoes/<id>/responder/` | Aprovar ou recusar (só POST) | login | 403 | só a dona do pet |
| `/adocoes/<id>/` | Detalhe da solicitação | login | só o autor | só a dona do pet |
| `/adocoes/relatorio/` e `/csv/` | Relatório e exportação | login | 403 | ✅ (só os próprios dados) |
| `/contas/cadastro/`, `/contas/login/` | Criar conta e entrar | ✅ | — | — |
| `/contas/perfil/`, `/contas/senha/` | Meus dados e troca de senha | login | ✅ | ✅ |
| `/admin/` | Django Admin | — | — | só superusuário |

(\*) Pet inativo só aparece para a própria ONG. Para todo o resto ele dá 404.

"Só a dona" é garantido no `get_queryset()` das views (ex.: `Pet.objects.filter(ong=request.user)`). Assim, a ONG que tenta abrir o pet de outra recebe **404**, e não 403: a resposta não confirma nem que o registro existe.

## Outros cuidados de segurança já aplicados

- **Ações que mudam dados só por POST** (logout, reativar, responder, cancelar), sempre com token CSRF. Aprovar uma adoção pede confirmação numa janela (modal), porque não dá para desfazer.
- **Dono e autor vêm do login, nunca do formulário:** a view passa `Pet(ong=request.user)` e `SolicitacaoAdocao(adotante=request.user, pet=...)` para o form, então não adianta mandar um campo `ong` ou `adotante` escondido no POST.
- **Upload de foto:** só JPG, PNG ou WEBP, até 3 MB, e o Pillow confere se o arquivo é mesmo uma imagem.
- **Ordenação da busca:** só aceita as opções da lista do formulário, então nada do usuário vai direto para o `order_by`.
- **CSV injection:** células que começam com `=`, `+`, `-` ou `@` ganham um apóstrofo na exportação, para o Excel não executar fórmulas.
- **Login:** o `next` da URL só redireciona para o próprio site (o `LoginView` do Django barra endereços externos) e a senha passa pelos validadores do Django no cadastro.
- **Dados pessoais:** e-mail e telefone do adotante só aparecem para a ONG dona do pet pedido; o contato da ONG só aparece para o adotante depois da aprovação.
