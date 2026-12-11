# Modelo de Dados - PataAmiga (Fase 2)

> Este documento substitui o modelo da Fase 1 (`abrigo`, `animal`, `pedido_adocao`). O que mudou e por quê está em [`docs/arquitetura/registro-alteracao-fase1-fase2.md`](../arquitetura/registro-alteracao-fase1-fase2.md). O DER fica em [`docs/diagramas/der-fase2.md`](../diagramas/der-fase2.md).

## 1. Visão geral

O banco é relacional e criado pelas migrations do Django. Localmente usamos SQLite; em produção, PostgreSQL. São três tabelas do domínio, uma por app:

| App Django | Model | Tabela |
| --- | --- | --- |
| `usuarios` | `Usuario` | `usuarios_usuario` |
| `pets` | `Pet` | `pets_pet` |
| `adocoes` | `SolicitacaoAdocao` | `adocoes_solicitacaoadocao` |

Campos com valores fixos (espécie, porte, status, tipo de usuário) usam `choices`: o banco guarda o código (`CAO`, `GRANDE`...) e a tela mostra o rótulo (`Cão`, `Grande`...).

---

## 2. Dicionário de dados

### `usuarios_usuario` – Usuario

Herda de `AbstractUser`. O login é feito por **e-mail** (não usamos `username`, `first_name` nem `last_name`).

| Campo | Tipo | Restrições | Descrição |
| --- | --- | --- | --- |
| `id` | BigInt | PK | Identificador |
| `email` | Varchar(254) | Not null, **unique** | Login. Salvo sempre em minúsculas |
| `password` | Varchar(128) | Not null | Hash da senha (PBKDF2 do Django) |
| `nome` | Varchar(150) | Not null | Nome da pessoa ou da ONG |
| `telefone` | Varchar(20) | Opcional, validado | Com DDD, ex.: `(61) 98765-4321` |
| `tipo_usuario` | Varchar(10) | `ADOTANTE` \| `ONG_ADMIN`, padrão `ADOTANTE` | Perfil de acesso (RBAC) |
| `cep` | Varchar(9) | Opcional, formato `00000-000` | Usado para consultar o ViaCEP |
| `logradouro` | Varchar(150) | Opcional | Preenchido pelo ViaCEP ou à mão |
| `bairro` | Varchar(100) | Opcional | Idem |
| `cidade` | Varchar(100) | Opcional | Idem. Usado no filtro de pets por cidade |
| `uf` | Char(2) | Opcional, 27 UFs | Idem. Usado no filtro por estado |
| `is_active`, `is_staff`, `is_superuser`, `last_login`, `date_joined` | — | Herdados do Django | Controle de conta e acesso ao `/admin` |

### `pets_pet` – Pet

| Campo | Tipo | Restrições | Descrição |
| --- | --- | --- | --- |
| `id` | BigInt | PK | Identificador |
| `nome` | Varchar(80) | Not null | Nome do pet |
| `especie` | Varchar(5) | `CAO` \| `GATO` \| `OUTRO` | Espécie |
| `raca` | Varchar(80) | Padrão `SRD` | Raça. `SRD` não consulta a API externa |
| `idade_meses` | SmallInt | ≥ 0 e ≤ 360 | Idade em meses (a tela mostra "2 anos e 3 meses") |
| `porte` | Varchar(7) | `PEQUENO` \| `MEDIO` \| `GRANDE` | Porte |
| `vacina_em_dia` | Boolean | Padrão `false` | Vacinação em dia |
| `castrado` | Boolean | Padrão `false` | Castrado |
| `descricao` | Text | Opcional | Personalidade, cuidados, história |
| `foto` | Varchar(100) | Opcional | Caminho da imagem em `media/pets/`. Sem foto, a tela usa `static/img/pet-padrao.svg` |
| `status` | Varchar(11) | `DISPONIVEL` \| `EM_PROCESSO` \| `ADOTADO` | Situação na adoção |
| `ativo` | Boolean | Padrão `true` | Exclusão lógica: `false` esconde o pet do site |
| `ong_id` | BigInt | **FK** → `usuarios_usuario.id`, `PROTECT` | ONG responsável (só usuários `ONG_ADMIN`) |
| `criado_em` | DateTime | Automático | Data do cadastro |

### `adocoes_solicitacaoadocao` – SolicitacaoAdocao

| Campo | Tipo | Restrições | Descrição |
| --- | --- | --- | --- |
| `id` | BigInt | PK | Identificador |
| `adotante_id` | BigInt | **FK** → `usuarios_usuario.id`, `CASCADE` | Quem pediu (só usuários `ADOTANTE`) |
| `pet_id` | BigInt | **FK** → `pets_pet.id`, `PROTECT` | Pet desejado |
| `mensagem_interesse` | Text | Not null, até 1000 caracteres | Por que a pessoa quer adotar |
| `data_solicitacao` | DateTime | Automático | Quando o pedido foi enviado |
| `status_pedido` | Varchar(8) | `PENDENTE` \| `APROVADO` \| `RECUSADO` | Situação do pedido |
| `observacao_ong` | Text | Opcional | Resposta/justificativa da ONG |
| `atualizado_em` | DateTime | Automático | Última alteração |

**Restrição única condicional** `uma_solicitacao_pendente_por_pet`: (`adotante_id`, `pet_id`) não pode se repetir enquanto `status_pedido = 'PENDENTE'`. Depois de recusado, o adotante pode pedir de novo.

---

## 3. Relacionamentos

| Relacionamento | Cardinalidade | `on_delete` | Motivo |
| --- | --- | --- | --- |
| Usuario (ONG) → Pet | 1 : N | `PROTECT` | Não dá para apagar uma ONG que ainda tem pets |
| Usuario (Adotante) → Solicitação | 1 : N | `CASCADE` | Se o adotante excluir a conta, os pedidos dele saem junto |
| Pet → Solicitação | 1 : N | `PROTECT` | Pet com histórico de pedidos não é apagado, só inativado (`ativo = false`) |

---

## 4. Regras de negócio no model

Ficam nos próprios models (e não só nas views) para valerem no site, no Django Admin e na API:

1. Só usuário `ONG_ADMIN` pode ser dono de pet; só `ADOTANTE` pode criar solicitação (`clean()`).
2. Pet inativo ou `ADOTADO` não recebe novas solicitações.
3. Ao receber o primeiro pedido, o pet passa de `DISPONIVEL` para `EM_PROCESSO`.
4. `SolicitacaoAdocao.aprovar()`: o pedido vira `APROVADO`, o pet vira `ADOTADO` e os outros pedidos pendentes do mesmo pet viram `RECUSADO` com uma mensagem automática. Tudo dentro de uma transação.
5. `SolicitacaoAdocao.recusar()`: se não sobrar nenhum pedido pendente, o pet volta para `DISPONIVEL`.

---

## 5. Normalização (3FN)

- **1FN:** todos os atributos são atômicos. O endereço foi quebrado em `cep`, `logradouro`, `bairro`, `cidade` e `uf`, e não há listas dentro de campos.
- **2FN:** todas as tabelas têm chave primária simples (`id`), então não existe dependência parcial.
- **3FN:** os atributos não-chave dependem só da chave:
  - os dados do adotante **não são copiados** na solicitação (na Fase 1 eram); a solicitação guarda só a FK;
  - a **cidade/UF do pet não é repetida** em `pets_pet`; vem da ONG pela FK `ong_id`;
  - o **temperamento da raça não fica no pet**, porque depende da raça e não do animal. Ele é buscado na TheDog/TheCatAPI.

**Desnormalização consciente (endereço x CEP):** em tese, `cep → cidade/uf` seria uma dependência transitiva dentro de `usuarios_usuario`. Mantivemos os campos no usuário porque:

1. o CEP não é chave nem é usado para relacionar tabelas; é só um dado de entrada;
2. em cidades pequenas um único CEP cobre a cidade inteira, então ele não determina logradouro e bairro;
3. se o ViaCEP estiver fora do ar, o usuário digita o endereço à mão.

Uma tabela própria de CEPs exigiria manter uma cópia da base dos Correios, o que foge do escopo do projeto.
