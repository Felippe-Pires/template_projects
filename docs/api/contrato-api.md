# Contrato da API e Plano de Integração Externa - Pata Amiga

## 1. Introdução
Este documento define o contrato inicial da API REST própria da plataforma **Pata Amiga** (exposta para consulta por terceiros) e detalha o plano técnico de consumo da API externa (*The Dog/Cat API*), contemplando os *endpoints*, métodos HTTP, códigos de estado, exemplos de respostas JSON e estratégias de tratamento de falhas, em conformidade com os requisitos da disciplina.

---

## 1.1. Status da implementação

Implementado em `src/api/` (Django REST Framework). Documentação interativa (Swagger UI) em `/api/v1/docs/`, schema OpenAPI em `/api/v1/schema/` e ReDoc em `/api/v1/redoc/`.

**Diferenças em relação ao contrato inicial (e por quê):**

| Ponto | Contrato inicial | Implementado | Motivo |
| --- | --- | --- | --- |
| Autenticação do `POST /pedidos-adocao/` | Utilizador externo, sem login | Exige JWT de uma conta **Adotante** (`POST /api/v1/auth/token/` com `email` e `password`) | O pedido vira uma `SolicitacaoAdocao` real, que a ONG analisa no site e que respeita as mesmas regras (pet indisponível, pedido pendente duplicado). O model exige um adotante cadastrado |
| `nome_adotante` / `contacto_adotante` | Obrigatórios | Opcionais; se enviados, entram no início da mensagem | O nome e o e-mail já vêm da conta autenticada |
| Lista de animais | Animais disponíveis | Todos os animais **ativos**; `status_disponivel` é `false` só para os já adotados. `?disponivel=true` filtra | Permite diferenciar adotados de disponíveis |
| Filtros | `especie`, `porte`, `page` | Os mesmos (aceitam minúsculas) + `cidade`, `uf`, `vacina_em_dia`, `castrado`, `disponivel`, `search`, `ordering` | Extras opcionais |
| Códigos de estado | 200, 500 / 201, 400 | Também `401` (sem token), `403` (conta de ONG), `404` (animal inexistente) e `429` (limite de requisições: 60/min anônimo, 120/min autenticado) | Segurança |
| Endpoints extras | — | `GET /animais/{id}/`, `GET /pedidos-adocao/` (pedidos do usuário), `POST /auth/token/` e `/auth/token/refresh/` | Necessários para o JWT e consulta |

---

## 2. API REST Própria (`/api/v1/`)
A aplicação disponibiliza *endpoints* estruturados em JSON para que sistemas externos possam consultar os animais disponíveis e submeter pedidos de adoção.

### 2.1. Listar Animais Disponíveis
Permite consultar a lista de animais registados na plataforma, suportando filtros opcionais por espécie e porte.

*   **URL-base e Endpoint:** `GET /api/v1/animais/`
*   **Parâmetros de Query (Opcionais):** 
    *   `especie` (ex: `cao`, `gato`)
    *   `porte` (ex: `pequeno`, `medio`, `grande`)
    *   `page` (para paginação de resultados)
*   **Códigos de Estado HTTP:** 
    *   `200 OK`: Sucesso na obtenção da listagem.
    *   `500 Internal Server Error`: Erro interno no servidor.
    *   `429 Too Many Requests`: Limite de requisições excedido.
*   **Exemplo de Resposta (JSON):**

    {
      "count": 15,
      "next": null,
      "previous": null,
      "results": [
        {
          "id": 1,
          "nome": "Max",
          "especie": "Cão",
          "raca": "Labrador Retriever",
          "porte": "Grande",
          "temperamento": "Brincalhão, dócil, energético",
          "status_disponivel": true,
          "abrigo_id": 3
        }
      ]
    }

### 2.2. Submeter Pedido de Adoção
Permite a submissão de um interesse de adoção por parte de um utilizador externo direcionado a um animal específico.

*   **Endpoint:** `POST /api/v1/pedidos-adocao/`
*   **Autenticação:** cabeçalho `Authorization: Bearer <access token>` de uma conta Adotante.
*   **Formato do Corpo (JSON):**

    {
      "animal_id": 1,
      "nome_adotante": "Ana Ferreira",
      "contacto_adotante": "ana.ferreira@email.com",
      "mensagem": "Gostaria de agendar uma visita para conhecer o Max."
    }

*   **Códigos de Estado HTTP:** 
    *   `201 Created`: Pedido registado com sucesso.
    *   `400 Bad Request`: Erro de validação (campos em falta, animal inexistente/indisponível ou pedido pendente duplicado).
    *   `401 Unauthorized` / `403 Forbidden`: sem token válido / conta que não é de Adotante.
*   **Exemplo de Resposta de Sucesso (JSON):**

    {
      "id": 12,
      "mensagem_sucesso": "Pedido submetido com sucesso! O abrigo entrará em contacto.",
      "data_pedido": "2026-10-06T18:00:00Z"
    }

---

## 3. Plano de Integração Externa (The Dog/Cat API)
A aplicação integra-se de forma ativa com a **The Dog/Cat API** para enriquecer automaticamente os perfis dos animais registados pelos abrigos.

*   **Finalidade:** Obter dinamicamente características comportamentais, níveis de energia e temperamento com base na raça escolhida pelo abrigo durante o cadastro do animal.
*   **Endpoints Consumidos:** Consultas parametrizadas por raça na API pública de cães e gatos.
*   **Implementação:** `src/pataamiga/integracoes.py`. Cães usam a TheDogAPI, gatos a TheCatAPI (`/v1/breeds/search?q=<raça>`, cabeçalho `x-api-key`); o campo `temperament` é traduzido para português e gravado em `Pet.temperamento`. O ViaCEP preenche o endereço no cadastro/perfil via a rota interna `/contas/cep/<cep>/`. Respostas ficam em cache (CEP: 24 h, raça: 7 dias) e o timeout vem de `EXTERNAL_API_TIMEOUT`.
*   **Autenticação e Segurança:** Utilização de chave de acesso (*API Key*) injetada de forma segura através de variáveis de ambiente no servidor, garantindo que nenhum segredo é exposto no repositório GitHub.
*   **Tratamento de Indisponibilidade e Exceções:**
    *   *Timeout / Falha de Ligação:* Caso a API externa demore demasiado tempo a responder ou esteja offline, o sistema apanha a exceção, grava o registo do animal com os dados manuais preenchidos pelo abrigo e emite um aviso informativo.
    *   *Regra para Animais "Sem Raça Definida" (SRD):* Se o abrigo selecionar a opção SRD/Vira-lata, o sistema evita o pedido HTTP externo para poupar recursos, atribuindo automaticamente a etiqueta comportamental personalizada.