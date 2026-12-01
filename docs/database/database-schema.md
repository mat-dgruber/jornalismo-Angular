# Database Schema — Portal Maria Izabela

<!-- Fonte canônica: derivada dos models Django (backend/{blog,artigos,projetos,materiais}/models.py), autoridade do esquema OLTP (guia-engenharia-banco-dados-schemas-resilientes.md §ERD). -->

> Documentação reversa do esquema relacional (PostgreSQL 16). Atualizar sempre que houver migração nova: o ERD abaixo é gerado a partir dos models Django, que são a fonte canônica.

```mermaid
erDiagram
    User {
        int id PK
        string username UK
        string email
        bool is_staff
        bool is_active
    }
    blog_post {
        int id PK
        string title
        string content
        int author_id FK "→ auth_user.id"
        datetime published_date
        string subtitle
        string slug UK
        string category
        string image "upload_to=capas/"
    }
    artigos_artigo {
        int id PK
        string titulo
        string subtitulo "null=True"
        text conteudo
        datetime data_publicacao
        string local_publicacao
        string link_externo "null=True"
        string imagem "upload_to=artigos/"
        string slug UK "gerado no save()"
        datetime created_at
        datetime updated_at
    }
    projetos_projeto {
        int id PK
        string titulo
        string subtitulo "null=True"
        text descricao
        text conteudo "null=True"
        date data_realizacao
        string tipo "choices: academico|pessoal"
        string link_externo "null=True"
        string imagem "upload_to=projetos/"
        string slug UK "gerado no save()"
        datetime created_at
        datetime updated_at
    }
    materiais_material {
        int id PK
        string name
        text description
        string file "upload_to=materiais, null=True"
        string image "upload_to=materiais"
        string category
        string slug UK "gerado no save()"
        string type "choices: gratuito|pago"
        string external_link "null=True"
        decimal price "max_digits=10, dp=2, null=True"
        datetime published_date
        datetime updated_date
    }

    User ||--o{ blog_post : "author (CASCADE)"
```

## Notas de implementação
- **Slugs únicos**: `Artigo`, `Projeto` e `Material` geram `slug` no `save()` com desduplicação numérica; `blog_post.slug` é `SlugField(unique=True)` preenchido pela aplicação.
- **Integridade referencial**: a única FK é `blog_post.author_id → auth_user.id` com `on_delete=CASCADE`.
- **Sem chaves estrangeiras entre domínios**: blog, artigos, projetos e materiais são independentes por desenho (módulos verticais).
- **Arquivos**: `ImageField`/`FileField` persistem metadados no banco; os binários vão para o bucket GCS (`GS_BUCKET_NAME`).
- **Cobertura de índices**: índices por `slug` (UK) e ordenações de listagem (`-data_publicacao`, `-data_realizacao`, `-published_date`) — revisar `CREATE INDEX CONCURRENTLY` em migrações futuras (DBENG-03).
