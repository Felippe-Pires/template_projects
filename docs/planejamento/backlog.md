# Backlog de Desenvolvimento - Fase 2 (PataAmiga)

## Etapa 1 – Base do projeto
- [x] **Configuração inicial:** projeto Django 5.2 em `src/`, `requirements.txt`, `.env.example` e `settings.py` pronto para SQLite (local) e PostgreSQL (produção).
- [x] **Modelos de dados (ORM):** `Usuario`, `Pet` e `SolicitacaoAdocao` com FKs, validações e migrations.
- [x] **Dados de demonstração:** comando `python manage.py popular_dados`.
- [x] **Documentação:** registro de alteração arquitetural, DER e dicionário de dados.

## Etapa 2 – Telas e regras
- [x] Cadastro, login, logout, perfil, troca de senha e controle de acesso (Adotante x ONG).
- [x] CRUD de pets (com exclusão lógica) e fluxo de solicitações (enviar, acompanhar, cancelar, aprovar, recusar).
- [x] Busca com filtros combinados e paginação.
- [x] Relatório com indicadores, exportação CSV e versão para impressão.
- [x] Templates responsivos com a identidade visual e páginas de erro 403/404/500.

## Etapa 3 – Integrações e API
- [ ] ViaCEP no cadastro (com timeout e fallback manual).
- [ ] TheDog/TheCatAPI no card "Sobre a raça" (sem consulta para SRD).
- [ ] API REST `/api/v1/` com DRF, JWT e Swagger (`/api/docs/`).
- [ ] Coleção do Insomnia/Postman em `docs/api/`.

## Etapa 4 – Testes e deploy
- [ ] Testes automatizados (`python manage.py test`) e roteiro de testes manuais.
- [ ] Deploy com HTTPS (Render) e README final.

## Etapa 5 – Segurança e apresentação
- [ ] SAST (Bandit + pip-audit) e DAST (OWASP ZAP) antes e depois das correções.
- [ ] Relatório em `docs/seguranca/` e roteiro da apresentação.
