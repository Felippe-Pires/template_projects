# DER – PataAmiga (Fase 2)

Diagrama gerado a partir dos models do Django (`src/usuarios`, `src/pets`, `src/adocoes`). O GitHub renderiza o bloco Mermaid abaixo automaticamente. Para exportar em PDF/PNG, cole o código em <https://mermaid.live>.

```mermaid
erDiagram
    USUARIO ||--o{ PET : "cadastra (ONG_ADMIN)"
    USUARIO ||--o{ SOLICITACAO_ADOCAO : "envia (ADOTANTE)"
    PET ||--o{ SOLICITACAO_ADOCAO : "recebe"

    USUARIO {
        bigint id PK
        varchar email UK "login"
        varchar password "hash PBKDF2"
        varchar nome
        varchar telefone
        varchar tipo_usuario "ADOTANTE | ONG_ADMIN"
        varchar cep
        varchar logradouro
        varchar bairro
        varchar cidade
        char uf
        boolean is_active
        boolean is_staff
        datetime date_joined
    }

    PET {
        bigint id PK
        varchar nome
        varchar especie "CAO | GATO | OUTRO"
        varchar raca "SRD se sem raça"
        smallint idade_meses
        varchar porte "PEQUENO | MEDIO | GRANDE"
        boolean vacina_em_dia
        boolean castrado
        text descricao
        varchar foto "caminho do arquivo"
        varchar status "DISPONIVEL | EM_PROCESSO | ADOTADO"
        boolean ativo "exclusão lógica"
        bigint ong_id FK
        datetime criado_em
    }

    SOLICITACAO_ADOCAO {
        bigint id PK
        bigint adotante_id FK
        bigint pet_id FK
        text mensagem_interesse
        datetime data_solicitacao
        varchar status_pedido "PENDENTE | APROVADO | RECUSADO"
        text observacao_ong
        datetime atualizado_em
    }
```

## Cardinalidades

- **Usuário (ONG) 1 : N Pet** – uma ONG cadastra vários pets; cada pet pertence a uma ONG.
- **Usuário (Adotante) 1 : N Solicitação** – um adotante pode enviar vários pedidos.
- **Pet 1 : N Solicitação** – um pet pode receber vários pedidos, mas só um termina `APROVADO`.

As tabelas de grupos e permissões do Django (`auth_group`, `usuarios_usuario_groups` etc.) foram omitidas porque não fazem parte do domínio.
