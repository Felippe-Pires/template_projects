<img src="src/static/img/logo.svg" alt="Logo do PataAmiga" width="72" align="left">

# PataAmiga

*Plataforma de gestão e intermediação de adoção animal*

<br clear="left">

[![Status](https://img.shields.io/badge/status-em_desenvolvimento-yellow)]()
[![Versão](https://img.shields.io/badge/versão-0.4.0-blue)]()
[![Licença](https://img.shields.io/badge/licença-acadêmica-lightgrey)]()

**Instituição:** Centro de Ensino Universitário de Brasília

**Curso:** Ciência da Computação  

**Disciplina:** Desenvolvimento Web  

**Turma / Semestre:** 2026.2

**Professor(a):** Felippe Pires Ferreira

**Status do projeto:** Em desenvolvimento (Fase 2 – Etapa 3: API REST, APIs externas e deploy no Render)

---

## Sumário

- [1. Descrição do projeto](#1-descrição-do-projeto)
- [2. Funcionalidades](#2-funcionalidades)
- [3. Demonstração](#3-demonstração)
- [4. Tecnologias utilizadas](#4-tecnologias-utilizadas)
- [5. Arquitetura](#5-arquitetura)
- [6. Organização dos diretórios](#6-organização-dos-diretórios)
- [7. Participantes](#7-participantes)
- [8. Como executar](#8-como-executar)
- [9. Configuração](#9-configuração)
- [10. Testes](#10-testes)
- [11. Uso de inteligência artificial](#11-uso-de-inteligência-artificial)
- [12. Contribuição e fluxo de trabalho](#12-contribuição-e-fluxo-de-trabalho)
- [13. Histórico de versões](#13-histórico-de-versões)
- [14. Limitações e próximos passos](#14-limitações-e-próximos-passos)
- [15. Licença, referências e contato](#15-licença-referências-e-contato)

---

## 1. Descrição do projeto

Muitos abrigos e associações de proteção animal enfrentam dificuldades em divulgar de forma organizada os animais disponíveis, dependendo muitas vezes de redes sociais que dispersam a informação. Isto dificulta a pesquisa por parte de potenciais adotantes e atrasa o processo de adoção. 

O **Pata Amiga** é uma plataforma web centralizada que conecta abrigos a famílias adotantes, simplificando a pesquisa, a triagem e a gestão dos perfis dos animais. O sistema conta com uma interface de gestão para as instituições e uma página pública de pesquisa rica em dados comportamentais.


### Objetivos

- **Objetivo geral:** Desenvolver uma aplicação web em Python e Django para centralizar a gestão e divulgação de animais disponíveis para adoção.
- **Objetivos específicos:**
  - Permitir o cadastro seguro de abrigos e o gerenciamento (CRUD) de perfis de animais.
  - Disponibilizar uma busca pública de animais com múltiplos filtros (espécie, porte, localização).
  - Integrar automaticamente os perfis das raças puras com características comportamentais via The Dog/Cat API.
  - Gerar relatórios de ocupação e histórico de adoções para os abrigos.
  - Disponibilizar os dados públicos através de uma API REST própria.

### Público-alvo

- **Gestores de Abrigos / Protetores Independentes:** Responsáveis por registar, gerir e atualizar o estado dos animais.
- **Adotantes (Público em Geral):** Pessoas à procura de um animal de estimação que utilizam a plataforma para pesquisar perfis e submeter pedidos de adoção.

---

## 2. Funcionalidades

| Funcionalidade | Descrição | Status |
| --- | --- | --- |
| Modelagem de dados | Models `Usuario`, `Pet` e `SolicitacaoAdocao` (3FN) com migrations e regras de aprovação | Implementada |
| Dados de demonstração | Comando `popular_dados` com contas de teste, 15 pets e solicitações | Implementada |
| Autenticação e perfis (RBAC) | Cadastro, login, perfil, troca de senha e acesso separado para Adotante e ONG | Implementada |
| Cadastro de pets (CRUD) | Criação, edição, exclusão lógica (inativar/reativar) e listagem de pets com foto | Implementada |
| Solicitações de adoção | Envio, acompanhamento, cancelamento, aprovação e recusa de pedidos | Implementada |
| Busca de pets | Filtros combinados por nome/raça, espécie, porte, idade, vacinação, castração, situação e cidade/UF, com paginação | Implementada |
| Relatório consolidado | Indicadores, filtros por período/status/espécie, exportação CSV e versão para impressão | Implementada |
| Interface | Templates responsivos com Bootstrap 5 e páginas de erro 403/404/500 personalizadas | Implementada |
| APIs externas | ViaCEP no cadastro (preenche o endereço) e TheDog/TheCatAPI para o temperamento da raça (sem consulta para SRD; se a API cair, o cadastro continua) | Implementada |
| API REST PataAmiga | Endpoints em `/api/v1/` com JWT e documentação Swagger em `/api/v1/docs/` | Implementada |
| Deploy | Render (gunicorn + PostgreSQL + WhiteNoise) com `build.sh` e `render.yaml` | Implementada |

### Requisitos não funcionais

- **Segurança:** Senhas protegidas, variáveis sensíveis em `.env` e acesso por HTTPS em produção. Avaliação via testes SAST/DAST.
- **Integração:** Tratamento de indisponibilidade e timeouts na comunicação com a API externa.
- **Usabilidade:** Interface responsiva para acesso via dispositivos móveis (Mobile First).

---

## 3. Demonstração

Os prints das telas entram junto com o deploy (Etapa 4). Enquanto isso, rode o projeto localmente e entre com as [contas de teste](#contas-de-teste-criadas-pelo-popular_dados).

| Tela | Rota | Quem usa |
| --- | --- | --- |
| Página inicial | `/` | Todos |
| Busca de pets (filtros + paginação) | `/pets/` | Todos |
| Detalhe do pet | `/pets/<id>/` | Todos |
| Cadastro e login | `/contas/cadastro/`, `/contas/login/` | Visitante |
| Solicitar adoção / Minhas solicitações | `/adocoes/solicitar/<id>/`, `/adocoes/minhas/` | Adotante |
| Meus pets / Cadastrar e editar pet | `/pets/meus/`, `/pets/novo/` | ONG |
| Solicitações recebidas (aprovar/recusar) | `/adocoes/recebidas/` | ONG |
| Relatório (CSV e impressão) | `/adocoes/relatorio/` | ONG |

A matriz completa de permissões está em [`docs/arquitetura/controle-de-acesso.md`](docs/arquitetura/controle-de-acesso.md).

**Vídeo / protótipo:** [URL do YouTube, Loom ou Figma]

---

## 4. Tecnologias utilizadas


| Camada | Tecnologia | Versão |
| --- | --- | --- |
| Linguagem | Python | 3.12+ |
| Backend e Frontend | Django (Arquitetura MVT) | 5.2 LTS |
| API Própria | Django REST Framework + SimpleJWT + drf-spectacular | 3.18 |
| Banco de dados | SQLite (local) / PostgreSQL (produção) | - |
| Configuração | python-decouple + dj-database-url (`.env`) | - |
| Estilização | HTML5, CSS3, Bootstrap 5 + Bootstrap Icons, fonte Nunito (Google Fonts) | 5.3 |
| Servidor / estáticos | Gunicorn + WhiteNoise | - |
| Análise de Segurança | Bandit e pip-audit (SAST) / OWASP ZAP (DAST) | - |
| Outras ferramentas | Git, GitHub, Draw.io (Diagramas), Figma (Protótipos) | - |

---


## 5. Arquitetura

```text
[Usuário] → [Interface / Frontend] → [API / Backend] → [Banco de dados]
```

**Decisões relevantes:**

- Uso do Django pela robustez e segurança no CRUD de informações.
- Integração da "The Dog/Cat API" no momento do cadastro do animal, utilizando lógica condicional para animais "Sem Raça Definida" (SRD), o que poupa requisições desnecessárias.
- Implementação de API REST própria para expor a lista pública de animais disponíveis para adoção, favorecendo parcerias externas futuras.

### Registro de Alteração Arquitetural (Fase 1 → Fase 2)

No começo do planejamento o grupo chegou a cogitar Node.js + Express no back-end. Na Fase 2 consolidamos tudo em **Python + Django + Django REST Framework**, que é o que a disciplina pede e o que mais rende para a entrega: ORM com migrations (o mesmo código roda em SQLite e PostgreSQL), Django Admin pronto, autenticação nativa com hash de senha e CSRF, e a API REST com Swagger saindo do mesmo projeto.

Junto com isso, o modelo de dados foi reestruturado (`abrigo`/`animal`/`pedido_adocao` → `Usuario`/`Pet`/`SolicitacaoAdocao`), o ator Veterinário ficou fora desta fase e o ViaCEP entrou como API externa principal. Detalhes e justificativas em [`docs/arquitetura/registro-alteracao-fase1-fase2.md`](docs/arquitetura/registro-alteracao-fase1-fase2.md).

### Controle de acesso

Cada tela verifica o perfil do usuário (Adotante ou ONG) com os mixins de `src/usuarios/mixins.py`, e cada ONG só enxerga e altera os próprios pets e pedidos. A matriz de permissões e os cuidados de segurança estão em [`docs/arquitetura/controle-de-acesso.md`](docs/arquitetura/controle-de-acesso.md).

### Endpoints principais (API REST em `/api/v1/`)

| Método | Rota | Acesso | Descrição |
| --- | --- | --- | --- |
| `POST` | `/api/v1/auth/token/` | Público | Login por e-mail e senha; devolve `access` e `refresh` (JWT) |
| `POST` | `/api/v1/auth/token/refresh/` | Público | Renova o token de acesso |
| `GET` | `/api/v1/animais/` | Público | Lista animais (filtros `especie`, `porte`, `cidade`, `uf`, `disponivel`, `search`, `ordering`, `page`) |
| `GET` | `/api/v1/animais/{id}/` | Público | Detalha um animal |
| `POST` | `/api/v1/pedidos-adocao/` | Adotante (JWT) | Envia um pedido de adoção |
| `GET` | `/api/v1/pedidos-adocao/` | JWT | Adotante: pedidos enviados. ONG: pedidos recebidos |
| `GET` | `/api/v1/docs/` | Público | Swagger UI (o schema OpenAPI está em `/api/v1/schema/`) |

Exemplo rápido:

```bash
curl "http://127.0.0.1:8000/api/v1/animais/?especie=cao&porte=grande"

TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"email":"ana@example.com","password":"pataamiga123"}' | python -c "import sys,json;print(json.load(sys.stdin)['access'])")

curl -X POST http://127.0.0.1:8000/api/v1/pedidos-adocao/ \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"animal_id": 1, "mensagem": "Gostaria de conhecer o animal."}'
```

Contrato detalhado e diferenças em relação à versão inicial: [`docs/api/contrato-api.md`](docs/api/contrato-api.md).

---
## 6. Organização dos diretórios e documentação

Toda a documentação técnica está organizada dentro da pasta [`docs/`](docs/):

- 📄 **Visão do Projeto:** [`docs/visao/`](docs/visao/)
- 🎯 **Casos de Uso:** [`docs/casos-de-uso/`](docs/casos-de-uso/) *(Contém os diagramas UML `.vsdx`/`.pdf` e a [Especificação Textual](docs/casos-de-uso/especificacao-casos-de-uso.md))*
- 🏗️ **Arquitetura do Sistema:** [`docs/arquitetura/`](docs/arquitetura/) *(inclui o [Registro de Alteração Fase 1 → Fase 2](docs/arquitetura/registro-alteracao-fase1-fase2.md) e o [Controle de acesso](docs/arquitetura/controle-de-acesso.md))*
- 🗄️ **Modelo de Dados:** [`docs/banco-de-dados/`](docs/banco-de-dados/) e **DER:** [`docs/diagramas/`](docs/diagramas/der-fase2.md)
- 🔌 **Contrato de API:** [`docs/api/`](docs/api/)
- 🔒 **Segurança (SAST/DAST):** [`docs/seguranca/`](docs/seguranca/)
- 🎨 **Protótipos e Identidade Visual:** [`docs/prototipos/`](docs/prototipos/)
- 📅 **Planejamento e Backlog:** [`docs/planejamento/`](docs/planejamento/)

```text
.
├── README.md
├── .env.example                  # Modelo das variáveis de ambiente (sem segredos)
├── requirements.txt              # Dependências com versão fixada
├── build.sh                      # Build do Render (pip, collectstatic, migrate)
├── render.yaml                   # Blueprint do Render (site + PostgreSQL)
├── docs/
│   ├── api/                      # Contrato da API REST e do plano de integração externa
│   ├── arquitetura/              # Arquitetura, registro Fase 1 → Fase 2 e controle de acesso
│   ├── banco-de-dados/           # Dicionário de dados (3FN)
│   ├── casos-de-uso/             # Diagrama UML e especificação dos casos de uso
│   ├── diagramas/                # DER da Fase 2 (Mermaid)
│   ├── planejamento/             # Backlog por etapa
│   ├── prototipos/               # Identidade visual e protótipos
│   ├── seguranca/                # Relatórios Bandit, pip-audit e OWASP ZAP (Etapa 5)
│   └── visao/                    # Documento de Visão
├── images/                       # Imagens da documentação
└── src/                          # Código-fonte (projeto Django)
    ├── manage.py
    ├── pataamiga/                # settings.py, urls.py, página inicial e mixin de formulários
    ├── usuarios/                 # Usuário customizado, cadastro/login/perfil e mixins de permissão
    ├── pets/                     # Model Pet, busca, CRUD e comando popular_dados
    ├── adocoes/                  # Solicitações, aprovação/recusa e relatório (CSV)
    ├── api/                      # API REST (DRF): serializers, viewsets, filtros, JWT e Swagger
    ├── templates/                # base.html, includes/, telas por app e páginas 403/404/500
    └── static/                   # CSS da identidade visual, JS e imagens (logo, ilustração, foto padrão)
```

| Diretório / arquivo | Função |
| --- | --- |
| `README.md` | Apresentação do projeto, objetivos, tecnologias e instruções de uso |
| `.env.example` | Modelo de variáveis de ambiente sem credenciais reais |
| `requirements.txt` | Dependências Python com versões fixadas |
| `docs/` | Artefatos técnicos, casos de uso, modelagem, planejamento e segurança |
| `images/` | Imagens e ativos gráficos da documentação |
| `src/` | Código-fonte da aplicação Django (back-end, templates e API) |

## 7. Participantes

| Nome | Matrícula | Função no projeto |
| --- | --- | --- |
| Vinicius Coelho de Matos Batista | 22508555 |  coordenação / backend / frontend / testes / documentação |
| Victor Hugo Cândido Feitoza Albuquerque Santos  | 22507444 | 	frontend, documentação, backend |
| João Paulo Costa Sales | 22503901 | frontend, documentação, backend,  |
| Matheus Lopes Cundari | 22652438 | backend, frontend, testes  |

**Professor(a) responsável:** Felippe Pires Ferreira

---

## 8. Como executar

### Pré-requisitos

- Git
- Python 3.12+
- PostgreSQL *(opcional: sem `DATABASE_URL` o projeto usa SQLite local)*

### Instalação e execução

```bash
# 1. Clonar o repositório
git clone https://github.com/vncscmb/PataAmiga.git
cd PataAmiga

# 2. Criar e ativar o ambiente virtual
python -m venv venv
source venv/Scripts/activate      # Windows (Git Bash)
# .\venv\Scripts\Activate.ps1     # Windows (PowerShell)
# source venv/bin/activate        # Linux/macOS

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar variáveis de ambiente
cp .env.example .env
# gere uma SECRET_KEY e cole no .env:
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# 5. Criar o banco e carregar os dados de demonstração
cd src
python manage.py migrate
python manage.py popular_dados

# 6. (opcional) criar um superusuário para o Django Admin
python manage.py createsuperuser

# 7. Executar a aplicação
python manage.py runserver
```

**Acesso local:** http://127.0.0.1:8000/ (site) e http://127.0.0.1:8000/admin/ (Django Admin)

### Contas de teste (criadas pelo `popular_dados`)

Todas usam a senha definida em `SENHA_DEMO` no `.env` (padrão local: `pataamiga123`).

| Perfil | E-mail | Observação |
| --- | --- | --- |
| ONG | `ong@example.com` | ONG Patas do Bem – Brasília/DF (10 pets) |
| ONG | `amigofiel@example.com` | Abrigo Amigo Fiel – Goiânia/GO (5 pets) |
| Adotante | `ana@example.com` | Tem pedido aprovado, recusado e pendentes |
| Adotante | `bruno@example.com` | Concorre com a Ana pelo Thor (teste de aprovação) |

Para recriar os dados do zero: `python manage.py popular_dados --limpar`.

> As contas de teste **não** têm acesso ao `/admin`. Para isso, crie um superusuário com `createsuperuser` (e não publique a senha dele).

### Implantação (Render)

- **Ambiente:** Render (Web Service Python + PostgreSQL)
- **URL de produção:** `https://<nome-do-servico>.onrender.com`
- **Observações:** o Django fica em `src/`, então o comando de start **não** pode ser o padrão do Render (`gunicorn app:app`, que gera `ModuleNotFoundError: No module named 'app'`).

**Opção A — serviço já criado** (Render → seu serviço → *Settings*):

| Campo | Valor |
| --- | --- |
| Build Command | `bash build.sh` |
| Start Command | `gunicorn --chdir src pataamiga.wsgi:application --bind 0.0.0.0:$PORT` |
| Health Check Path | `/` |

Depois crie um banco em *New → PostgreSQL* e, em *Environment*, cadastre:

| Variável | Valor |
| --- | --- |
| `SECRET_KEY` | chave gerada (`python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`) |
| `DEBUG` | `False` |
| `DATABASE_URL` | *Internal Database URL* do PostgreSQL criado |
| `SERVE_MEDIA` | `True` (fotos enviadas; ver limitação abaixo) |
| `THEDOGAPI_KEY` / `THECATAPI_KEY` | chaves gratuitas de thedogapi.com / thecatapi.com |
| `POPULAR_DADOS` | `true` na primeira vez (carrega as contas e pets de demonstração) |
| `SENHA_DEMO` | senha das contas de demonstração (use uma diferente da local) |
| `DJANGO_SUPERUSER_EMAIL` / `DJANGO_SUPERUSER_PASSWORD` | cria o acesso ao `/admin` (o plano free não tem Shell) |

`ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` **não** precisam ser preenchidos: o `settings.py` usa o `RENDER_EXTERNAL_HOSTNAME` que o próprio Render injeta.

**Opção B — Blueprint:** *New → Blueprint* e escolha o repositório; o [`render.yaml`](render.yaml) cria o site e o banco já configurados e pede só os valores secretos.

**Limitações do plano gratuito:** o disco é efêmero (fotos enviadas somem a cada deploy/reinício; para persistir use um storage externo como Cloudinary ou S3), o serviço "dorme" após minutos sem acesso e o PostgreSQL free expira após 30 dias.

---

## 9. Configuração

| Variável | Obrigatória | Descrição | Exemplo |
| --- | --- | --- | --- |
| `SECRET_KEY` | Sim | Chave de segurança do Django (gerar uma por ambiente) | `[gerar localmente]` |
| `DEBUG` | Sim | Modo de depuração. **Sempre `False` em produção** | `True` |
| `ALLOWED_HOSTS` | Sim | Domínios aceitos, separados por vírgula | `127.0.0.1,localhost` |
| `CSRF_TRUSTED_ORIGINS` | Em produção | Origens HTTPS confiáveis para formulários | `https://pataamiga.onrender.com` |
| `DATABASE_URL` | Não | Conexão com o PostgreSQL. Vazio = SQLite local | `postgresql://user:senha@host:5432/pataamiga` |
| `SECURE_SSL_REDIRECT` | Não | Redireciona HTTP → HTTPS quando `DEBUG=False` | `True` |
| `SECURE_HSTS_SECONDS` | Não | Tempo do header HSTS em produção | `3600` |
| `THEDOGAPI_KEY` | Não | Chave da TheDogAPI (sem ela a API responde com limite menor) | `[sua chave]` |
| `THECATAPI_KEY` | Não | Chave da TheCatAPI | `[sua chave]` |
| `SERVE_MEDIA` | Não | Faz o Django servir as fotos enviadas com `DEBUG=False` (Render sem storage externo) | `True` |
| `POPULAR_DADOS` | Não | `true` no build do Render roda o `popular_dados` | `true` |
| `DJANGO_SUPERUSER_EMAIL` / `DJANGO_SUPERUSER_PASSWORD` | Não | Cria o superusuário no build do Render | `[defina]` |
| `EXTERNAL_API_TIMEOUT` | Não | Timeout (s) das chamadas às APIs externas | `5` |
| `SENHA_DEMO` | Não | Senha das contas criadas pelo `popular_dados` | `[defina uma]` |

Credenciais reais devem ficar apenas no arquivo `.env` (não versionado). O modelo completo está em [`.env.example`](.env.example).

---

## 10. Testes

Para executar a suíte de testes automatizados do Django, utilize o comando abaixo dentro da pasta `src/`:

```bash
python manage.py test
```

| Tipo | Ferramenta | O que verifica |
| --- | --- | --- |
| Unitários | unittest / Django Test Framework | Regras de negócio isoladas, validações de modelos e formulários|
| Integração |Django REST Framework APIClient | Endpoints da API, rotas de visualização e persistência no banco de dados |
| Manuais | Checklist interno em docs/ | Fluxos principais da interface e navegação do usuário |

**Cobertura atual:** não medida

---

## 11. Uso de inteligência artificial

Este repositório segue a política de uso de IA da disciplina (semáforo pedagógico):

![Política de uso de IA — semáforo](images/semaforo.png)

| Situação | Significado |
| --- | --- |
| **Vermelho — uso proibido** | Atividades de autonomia intelectual (ex.: provas presenciais sem consulta). |
| **Amarelo — uso limitado** | IA pode ser ferramenta auxiliar, desde que haja declaração de uso. |
| **Verde — uso permitido** | Uso livre ao longo da atividade acadêmica. |

- ### Declaração de uso

- **Houve uso de IA neste projeto?** Sim
- **Ferramentas utilizadas:** Google Gemini, ChatGPT e Claude (Anthropic)
- **Finalidade:** Fase 1: dúvidas sobre comandos Git, estruturação do README e organização de arquivos no terminal. Fase 2: apoio como "par de programação" na estrutura do projeto Django, models, views, templates, configuração e documentação técnica, com revisão e testes feitos pelo grupo
- **O que NÃO foi delegado à IA:** A definição do tema do projeto, o desenho do diagrama de casos de uso e a tomada de decisões de arquitetura

---

## 12. Contribuição e fluxo de trabalho

### Branches do projeto

- `main` — versão estável e pronta para entrega/avaliação
- `feat/cadastro-abrigos` — implementação do módulo de abrigos
- `feat/cadastro-animais` — implementação do catálogo e cadastro de animais
- `feat/pedidos-adocao` — implementação do fluxo de pedidos de adoção
- `fix/autenticacao` — correções em rotas e autenticação do sistema
- `docs/atualizacao-readme` — alterações na documentação do repositório

### Padrão de Commits

Mensagens curtas, diretas e no imperativo:

- `feat: adiciona modelo de dados para animais`
- `fix: corrige validacao do formulario de adocao`
- `docs: atualiza instrucoes de execucao no readme`

### Passo a passo para contribuição

1. Criar uma nova branch a partir da `main`.
2. Implementar as alterações e testar localmente.
3. Subir a branch para o GitHub.
4. Abrir um *Pull Request* para revisão e aprovação da equipe antes de integrar à `main`.

**Issues e quadro de tarefas:** [link do GitHub Projects, Trello ou similar]

---

## 13. Histórico de versões

| Versão | Data | Descrição |
| --- | --- | --- |
| `0.4.0` | 2026-12-11 | Fase 2 – Etapa 3: API REST em `/api/v1/` (animais, pedidos de adoção, JWT, Swagger), integração com ViaCEP e TheDog/TheCatAPI (temperamento da raça), correção do deploy no Render (`build.sh`, `render.yaml`, start command) e testes automatizados |
| `0.3.0` | 2026-12-03 | Fase 2 – Etapa 2: cadastro/login com perfis (RBAC), CRUD de pets, fluxo de solicitações, busca com filtros e paginação, relatório com CSV e impressão, templates responsivos e páginas de erro |
| `0.2.0` | 2026-12-02 | Fase 2 – Etapa 1: projeto Django em `src/`, models em 3FN, configuração por `.env`, dados de demonstração e registro de alteração arquitetural |
| `0.1.0` | 2026-10-07 | Conclusão da Fase 1: Especificação de casos de uso, planejamento do backlog, arquitetura e protótipos de telas |
| `0.0.1` | 2026-10-01 | Estrutura inicial do repositório e organização de pastas |

---

## 14. Limitações e próximos passos

### Problemas conhecidos

- Módulo veterinário (UC09 e UC10) fora do escopo da Fase 2
- A busca por cidade diferencia acentos ("brasilia" não acha "Brasília")
- As fotos enviadas ficam no disco do servidor; no Render esse disco é apagado a cada deploy (use `SERVE_MEDIA=True` para exibi-las enquanto durarem e um storage externo para persistir)

### Roadmap

- [x] Setup inicial do ambiente Django (SQLite local / PostgreSQL via `DATABASE_URL`)
- [x] Criação e migração dos modelos (`Usuario`, `Pet`, `SolicitacaoAdocao`)
- [x] Autenticação, CRUD, busca e relatório (Etapa 2)
- [x] ViaCEP, TheDog/TheCatAPI e API REST com Swagger (Etapa 3)
- [x] Deploy no Render (`build.sh`, `render.yaml`)
- [ ] Testes automatizados e deploy com HTTPS (Etapa 4)
- [ ] Análise SAST/DAST e apresentação (Etapa 5)

---

## 15. Licença, referências e contato

**Licença:** Uso exclusivamente acadêmico.

Este material destina-se a fins educacionais no âmbito da disciplina.

### Documentação complementar

- Casos de uso: [`docs/casos-de-uso/`](docs/casos-de-uso/)
- Especificação textual dos Casos de Uso: [`docs/casos-de-uso/especificacao-casos-de-uso.md`](docs/casos-de-uso/especificacao-casos-de-uso.md)
- Registro de alteração arquitetural: [`docs/arquitetura/registro-alteracao-fase1-fase2.md`](docs/arquitetura/registro-alteracao-fase1-fase2.md)
- Controle de acesso (RBAC): [`docs/arquitetura/controle-de-acesso.md`](docs/arquitetura/controle-de-acesso.md)
- Modelo de dados e DER: [`docs/banco-de-dados/modelo-dados.md`](docs/banco-de-dados/modelo-dados.md) · [`docs/diagramas/der-fase2.md`](docs/diagramas/der-fase2.md)
- Planejamento e backlog: [`docs/planejamento/backlog.md`](docs/planejamento/backlog.md)
- Protótipos e identidade visual: [`docs/prototipos/README.md`](docs/prototipos/README.md)

### Referências

- Documentação Oficial do Django: https://docs.djangoproject.com/
- Documentação Oficial do PostgreSQL: https://www.postgresql.org/docs/
- Documentação da The Dog API: https://thedogapi.com/

### Contato

Dúvidas sobre o projeto: [jotape152006@gmail.com] ou abra uma *issue* no repositório.
