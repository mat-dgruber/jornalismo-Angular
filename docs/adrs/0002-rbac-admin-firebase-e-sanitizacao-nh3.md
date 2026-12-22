<!--
================================================================================
LOG DE MANUTENÇÃO DE DOCUMENTAÇÃO
--------------------------------------------------------------------------------
Data       | Autor          | Descrição
--------------------------------------------------------------------------------
2026-12-18 | Antigravity    | Criação da ADR 0002 (RBAC Admin Firebase e nh3).
================================================================================
-->

# ADR 0002: RBAC Admin Firebase, `/api/auth/me/` e sanitização XSS server-side com `nh3`

| Metadado | Detalhe |
| :--- | :--- |
| **Status** | **Aprovada** (2026-12-18) |
| **Decisores** | Matheus Diniz |
| **Tags** | `[security]`, `[backend]`, `[auth]` |
| **Impacto Sistêmico** | Alto (todas as mutações REST, painel admin e conteúdo HTML) |
| **ADRs Relacionadas** | ADR 0001 |

## Contexto
Qualquer conta autenticada no Firebase conseguia mutar registros nos 4 ViewSets e listar `/api/blog/users/`, e campos HTML do Quill eram persistidos sem sanitização server-side.

## 2. Decisão de Arquitetura
1. **Autorização central no backend:** `FirebaseAuthentication` exige `admin: true` **ou** (`email_verified: true` + e-mail em `settings.ADMIN_EMAILS`) para sincronizar `user.is_staff`.
2. **Permissão `IsPortalAdmin`:** aplicada a todas as mutações dos 4 ViewSets, `/api/blog/users/` e `UsageStatsView` (`IsAdminUser`).
3. **Contrato único front/back:** endpoint `GET /api/auth/me/` consumido por `AuthService.isAdmin$` e `authGuard` (sem duplicar allowlist no frontend).
4. **Sanitização XSS server-side:** biblioteca Rust-backed `nh3` aplicada em `Post.content`, `Artigo.conteudo` e `Projeto.conteudo` com `link_rel="noopener noreferrer"`.
5. **Deploy seguro:** `backend-ci.yml` usa `--update-env-vars` com delimitador `^@^` para suportar valores CSV em `ALLOWED_HOSTS` e `ADMIN_EMAILS`.

## Consequências
- **Positivas:** elimina Broken Access Control e XSS armazenado; evita lockout em deploy.
- **Cuidados:** exige configurar os GitHub Secrets `ADMIN_EMAILS` e `ALLOWED_HOSTS` antes do deploy em produção.
