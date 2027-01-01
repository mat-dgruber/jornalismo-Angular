# Changelog

Todas as mudanças notáveis deste projeto são documentadas aqui.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e o versionamento segue [SemVer 2.0.0](https://semver.org/lang/pt-BR/).

## [Unreleased]

## [0.3.0 / frontend 0.2.0] - 2027-01-01
### Adicionado
- Nova seção **Vídeos & Aparições** (YouTube e Instagram): app Django `videos` com preview de metadados (`oEmbed`/Open Graph) protegido contra SSRF (IP pinning, allowlist estrita, throttle `15/min`), fallback seguro para Instagram sem capa, bloqueio de URL normalizada duplicada, página pública `/videos` com filtros por plataforma e participação, seção na Home e CRUD admin (`/admin/videos`, `/videos/novo`, `/videos/editar/:slug`).

### Segurança
- RBAC administrativo estrito no backend (`IsPortalAdmin`, `email_verified=True` para fallback `ADMIN_EMAILS`, `GET /api/auth/me/`).
- Sanitização XSS server-side com `nh3` nos serializers de `Post`, `Artigo` e `Projeto`.
- Hardening de `settings.py` (fail-fast em `SECRET_KEY`, `ssl_require` apenas em Postgres), `backend/.dockerignore`, `backend/Dockerfile` non-root e `backend-ci.yml` com `--update-env-vars ^@^...`.
- Headers `Content-Security-Policy` e `Permissions-Policy` em `firebase.json` / `frontend/firebase.json`.

### Arquitetura & Performance
- Vertical slices enxutos (`<app>/use_cases.py` com `@transaction.atomic`) nos 4 domínios + contrato `import-linter` atualizado.
- Resiliência defensiva em `usage_stats.py` (timeout, retry com jitter, circuit breaker) e `wait_for_db.py` (backoff exponencial com limite).
- Lazy loading nas 24 rotas Angular, `quill.snow.css` carregado sob demanda via `assets/quill/`, `resilienceInterceptor` e parser RFC 9457.
- Remoção dos 17 `<main>` duplicados, tokens para 3 temas, `prefers-reduced-transparency`, Container Queries e SEO/GEO unificado (`5526357506410764`).

### Testes & Governança
- `playwright.config.ts` com `webServer`, smoke E2E determinístico (`e2e/portal.spec.ts`) e deploy gate (`needs: [build, e2e]`).
- Documentação enxuta em `docs/domains/`, ADRs 0002–0003, `Makefile` alinhado e manifesto saneado.

## [0.2.0] - 2026-12-01
### Adicionado
- Redesign editorial do portal Angular (paleta Paper/Lilac/Plum, tipografia Cormorant Garamond + Plus Jakarta Sans, sistema de cantos invertidos `.notch-*`, Hero com mini-card Último Artigo, Artigos 60/40 com filtro por publicação, Vitrine de Materiais, Projetos em seção escura, Sobre Mim com 3 pilares e Bento Card de Contato).
