# Registro de Alteração Arquitetural (Fase 1 → Fase 2)

**Data:** 02/12/2026
**Status:** aceito pelo grupo
**Responsáveis:** João Paulo, Matheus, Victor Hugo e Vinicius

Este documento registra o que mudou entre o planejamento da Fase 1 e a implementação da Fase 2, e por quê. A ideia é que quem ler os documentos da Fase 1 (`docs/banco-de-dados/`, `docs/api/`, `docs/casos-de-uso/`) entenda de onde vieram as diferenças em relação ao código.

---

## 1. Stack: consolidação em Python + Django + DRF

**Antes:** no rascunho inicial do grupo, antes da entrega da Fase 1, chegou a ser considerada uma stack com Node.js + Express no back-end.

**Decisão:** todo o back-end é feito em **Python 3.12+ com Django 5.2 (LTS)** e **Django REST Framework**.

**Motivos:**

- É o que a disciplina exige para o back-end, e os documentos da Fase 1 já apontavam o padrão MVT.
- O **ORM + migrations** do Django resolve a criação e a evolução do banco sem escrever SQL na mão, e funciona igual no SQLite (local) e no PostgreSQL (produção).
- O **Django Admin** dá uma tela de gestão pronta para conferir os dados durante o desenvolvimento e na apresentação.
- O **sistema de autenticação nativo** (hash de senha com PBKDF2, sessões, `@login_required`, proteção CSRF) evita a gente implementar segurança "do zero".
- O **DRF** + `drf-spectacular` gera a API REST e a documentação Swagger a partir do mesmo código, o que economiza tempo na entrega.

**O que perdemos:** com Node teríamos JavaScript nos dois lados. Como as telas são renderizadas pelo próprio Django (templates), isso não fez falta.

---

## 2. Modelo de dados reestruturado

O modelo da Fase 1 tinha `abrigo`, `animal` e `pedido_adocao`. Na Fase 2 ele virou `Usuario`, `Pet` e `SolicitacaoAdocao`:

| Fase 1 | Fase 2 | Por quê |
| --- | --- | --- |
| Tabela `abrigo` (com `senha` própria) | `Usuario` com `tipo_usuario = ONG_ADMIN` | Um único model de login para ONGs e adotantes. Reaproveita a autenticação do Django e permite controle de acesso por perfil (RBAC) com um campo só. |
| `pedido_adocao.nome_adotante` e `contacto_adotante` | FK `adotante` → `Usuario` (`ADOTANTE`) | Antes os dados do adotante eram copiados em cada pedido (redundância que quebra a 3FN). Agora o adotante tem conta e consegue acompanhar os próprios pedidos. |
| `animal.status_disponivel` (booleano) | `Pet.status` (`DISPONIVEL`, `EM_PROCESSO`, `ADOTADO`) + `Pet.ativo` | Um booleano não representava o pet "em análise". O campo `ativo` faz a exclusão lógica sem perder o histórico. |
| `animal.temperamento` | Removido do banco | Temperamento depende da **raça**, não do pet (dependência transitiva `pet → raça → temperamento`). Na Etapa 3 ele é consultado na TheDog/TheCatAPI e exibido no card "Sobre a raça". |
| — | `idade_meses`, `vacina_em_dia`, `castrado`, `descricao`, `foto`, `criado_em` | Informações que o adotante precisa para decidir e que a busca usa como filtro. |
| — | `status_pedido`, `observacao_ong`, `atualizado_em` | Fluxo de aprovação/recusa do caso de uso UC06. |
| Endereço do abrigo (só citado no UC01) | `cep`, `logradouro`, `bairro`, `cidade`, `uf` no `Usuario` | Preenchido com o ViaCEP. A cidade/UF do pet vem da ONG dona dele, sem repetir o dado na tabela de pets. |

O dicionário completo está em [`docs/banco-de-dados/modelo-dados.md`](../banco-de-dados/modelo-dados.md) e o DER em [`docs/diagramas/der-fase2.md`](../diagramas/der-fase2.md).

---

## 3. Ajustes de escopo nos casos de uso

- **UC01 – Registar Abrigo:** virou o cadastro de usuário do tipo ONG (mesma tela de cadastro, com o tipo escolhido).
- **UC09 – Registar Ficha Médica e UC10 – Emitir Parecer de Saúde (ator Veterinário):** ficam **fora da Fase 2**. A parte de saúde foi simplificada para os campos `vacina_em_dia` e `castrado`, mantidos pela própria ONG. Um módulo veterinário completo fica como próximo passo.
- **UC08 – Submeter Candidatura:** continua exigindo login, como já estava na especificação. O banco agora impede dois pedidos pendentes do mesmo adotante para o mesmo pet.
- **UC06 – Analisar Pedidos:** ao aprovar um pedido, o pet vira `ADOTADO` e os outros pedidos pendentes daquele pet são recusados automaticamente, com uma mensagem para o adotante.

---

## 4. APIs externas

- **ViaCEP (nova, principal):** busca o endereço pelo CEP no cadastro de usuários e ONGs. Não precisa de chave.
- **TheDogAPI / TheCatAPI (mantida, complementar):** informações da raça para adoção responsável. As chaves ficam só no `.env`. Pets SRD não disparam a consulta, como já estava previsto na Fase 1.
- As duas usam timeout curto e têm fallback: se a API cair, o sistema continua funcionando e o usuário preenche os dados à mão.

---

## 5. Rotas da API própria

O contrato da Fase 1 (`docs/api/contrato-api.md`) usava `/api/v1/animais/` e `/api/v1/pedidos-adocao/`. Para seguir os nomes dos models, as rotas passam a ser `/api/v1/pets/`, `/api/v1/adocoes/` e `/api/v1/estatisticas/`, com autenticação JWT e Swagger em `/api/docs/`. O contrato será atualizado na Etapa 3.

---

## 6. Identidade visual

A paleta da Fase 1 (azul oceano + verde) foi trocada por tons mais quentes, que combinam mais com o tema de adoção:

| Uso | Cor |
| --- | --- |
| Primária (botões, logo) | Terracota `#E07A5F` |
| Texto e navbar | Azul-petróleo escuro `#3D405B` |
| Destaques / sucesso | Verde-petróleo `#2A9D8F` |
| Fundo | Creme `#F4F1DE` |

Na Etapa 2, ao montar as telas, vimos que texto branco sobre `#E07A5F` e sobre `#2A9D8F` não passa no contraste mínimo da WCAG (4,5:1). Por isso botões, links e selos com texto branco usam tons mais escuros das mesmas cores (`#A84D35` e `#1E7A6F`); os tons originais continuam no logo e nos detalhes decorativos. A fonte escolhida foi a **Nunito** (Google Fonts), arredondada e fácil de ler. Tudo fica em `src/static/css/pataamiga.css`.

---

## 7. Organização do repositório

O código fica em `src/`, como no template da disciplina, e a documentação continua em `docs/`. Foram criadas as pastas `docs/diagramas/` (DER da Fase 2) e `docs/seguranca/` (relatórios SAST/DAST da Etapa 5).
