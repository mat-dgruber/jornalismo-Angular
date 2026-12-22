# Blog (Ensaios) — Regras de Negócio

## 1. Regras de Validação e Formatação
- HTML rico sanitizado server-side com `nh3` (`config.sanitization.sanitize_rich_html`) quando aplicável.
- Imagens convertidas para WebP no `save()`. Inclui `@action` `GET /api/blog/users/` restrito a administradores (`IsPortalAdmin`).

## 2. Máquina de Estados e Ciclo de Vida
- Publicado diretamente após persistência atômica (`@transaction.atomic` em `use_cases.py`).

## 3. Matriz de Permissões e Acessos
- `GET` (list/retrieve): público (`AllowAny`).
- `POST`/`PUT`/`PATCH`/`DELETE`: apenas administrador verificado (`IsAuthenticated` + `IsPortalAdmin` + `IsUnderUsageLimit`).

## 4. Auditoria, Rastreabilidade e Privacidade
- Erros retornados em RFC 9457 (`application/problem+json`) sem vazar stack traces.
