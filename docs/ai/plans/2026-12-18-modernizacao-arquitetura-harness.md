# Plano de Modernização Completa — Arquitetura, Harness & AI-Guides v2.23.0 (v5 — Homologado Pós-Goldfish EGM)

- **Data:** 2026-12-18
- **Projeto:** Maria Izabela | Comunicação, Jornalismo & Teologia (`jornalismo-Angular`)
- **Tipo de Projeto:** WEB Fullstack (Angular `20.3.17` + PrimeNG `20` SSG/Firebase Hosting · Django `5.2.14` DRF + Postgres 16 / Cloud Run)
- **Estratégia:** Ondas Incrementais (fases independentes, deployável e com rollback por onda) · Evolução *in-place* (sem quebrar UX atual)
- **Status:** Pronto para Aprovação Explícita do Usuário (todas as 4 rodadas do `goldfish-critic` EGM endereçadas)

---

## 1. Resumo Executivo & Diagnóstico Empírico

A auditoria direta no código-fonte e em `docs/ai/setup-manifest.yaml` (`ai-guides v2.23.0`) revelou lacunas **P0 de segurança em produção**, desalinhamento do harness/CI e dívidas de performance, acessibilidade e testes:

| Eixo | Estado Atual (Evidência) | Alvo (AI-Guides v2.23.0 — Pragmático) |
| :--- | :--- | :--- |
| **Harness & CI** | `setup-manifest.yaml` com guias não aplicáveis (`machine-learning`, `desktop`, `mobile`, `backlog-executivo`) e falhas em `GLASS-02`, `WEBP-02/03`; `Makefile` com targets legados FastAPI/Alembic e `make test` divergente do CI; `backend-ci.yml` sem `ruff`, `lint-imports` e sem trigger no próprio workflow; `backend/Dockerfile` roda como `root`. | Manifesto enxuto 100% `pass` para web fullstack; `Makefile` unificado (`uv run pytest`); CI corrigido; `backend/Dockerfile` non-root com `collectstatic` no build. |
| **Segurança (P0)** | Qualquer usuário autenticado no Firebase (`is_staff=False`) muta dados nos 4 ViewSets e lista `/api/blog/users/`; zero sanitização XSS server-side; fallback hardcoded em `SECRET_KEY`; `ALLOWED_HOSTS=*` e `--set-env-vars` no `backend-ci.yml`; `backend/env_vars.yaml` rastreado no Git; `firebase.json` sem CSP. | RBAC admin estrito (backend como fonte única exigindo `email_verified=True` + `GET /api/auth/me/` consumido pelo `authGuard`), sanitização server-side com `nh3`, fail-fast em `SECRET_KEY` com `settings_test.py` seguro, `--update-env-vars` no Cloud Run, remoção de `env_vars.yaml` do Git, CSP explícito + `Permissions-Policy`. |
| **Backend & DB** | `ModelViewSet` acoplado ao ORM; `usage_stats.py` sem timeout/retry/circuit breaker; `wait_for_db.py` em loop infinito; `/scalar` sem versão pinada nem SRI; 0 `Meta.indexes` nos models. | Vertical slices enxutos (`<app>/use_cases.py` com `@transaction.atomic` nas escritas), `import-linter` preservando `serializers`, resiliência em clientes externos, Scalar pinado + SRI, `Meta.indexes` padrão Django, `CACHES` explícito. |
| **Frontend & UI/UX** | 22 rotas eager (Quill no bundle inicial); 0 `OnPush`; 17 `<main>` aninhados; apenas 1 tema (`darkModeSelector: false`); sem `prefers-reduced-transparency`; `80vh`/`85vh`; 0 Container Queries; sem estados de erro/loading em várias telas; JSON-LD sem marcador dinâmico; Lattes divergente e `/blog` órfão. | Lazy loading + `quill.snow.css` via `assets/quill/` (imune a `outputHashing: "all"`) + `OnPush` + `rxResource`/Signals + `takeUntilDestroyed()`; timeout/retry GET + parser RFC 9457; 1 `<main>` único; 3 temas (`[data-theme="light|dark|high-contrast"]`); `prefers-reduced-transparency`; Container Queries nas tabelas admin; `NgOptimizedImage`; JSON-LD isolado com `data-seo-dynamic="article"`. |
| **Testes & QA** | Backend sem `tests/{unit,integration,e2e}`; Frontend com Karma `branches: 65%`, 4 arquivos críticos sem spec, 0 testes Playwright E2E (e `playwright.config.ts` sem `webServer`), sem ESLint template a11y, Stylelint ou `axe-core`. | Cobertura `>= 80%` (backend `--cov` + frontend incluindo `branches`), regressão RBAC/XSS, Playwright E2E com `webServer` + mocks `page.route` + `@axe-core/playwright`, ESLint a11y + Stylelint no CI. |
| **Documentação** | `docs/domains/` sem os 4 domínios; `docs/adrs/README.md` vazio; `system-design.md` incompleto; `system-overview.md` e `AGENTS.md` desatualizados. | 4 domínios enxutos validados por `validate_domains.py`, ADRs 0002–0003 + índice, `system-design.md`, `system-overview.md`, `openapi.json`, `AGENTS.md` e `CHANGELOG.md` sincronizados. |

---

## 2. Critérios Globais de Sucesso

1. **Zero regressão em produção:** Portal público (SSG) e painel admin permanecem 100% operacionais ao final de cada onda.
2. **Segurança verificada:** Mutações (`POST/PUT/PATCH/DELETE`), `/api/blog/users/` e `UsageStatsView` por token Firebase sem privilégio admin (ou com `email_verified=False`) retornam `403` em RFC 9457 (`application/problem+json`); payloads HTML com `<script>`/`onerror` são sanitizados via `nh3`.
3. **Qualidade automatizada:** Cobertura `>= 80%` (statements, branches, functions, lines) no frontend e `>= 80%` no backend; `ruff`, `ty`, `lint-imports`, `eslint`, `stylelint`, `lint:deps`, `security-audit`, `gitleaks` e Playwright E2E + `axe-core` verdes no CI.
4. **Harness limpo:** `setup-manifest.yaml` sem `fail`/`partial` nos guias aplicáveis e scripts `.agents/scripts/adr/validate_adrs.py`, `.agents/scripts/domains/validate_domains.py` e `.agents/scripts/harness/verify_hooks.py` retornando exit code `0`.

---

## 3. Mapa de Ondas & Dependências

```mermaid
flowchart LR
  W0["Onda 0: Saneamento do Harness, CI & DevOps"] --> W1["Onda 1: Segurança Zero-Trust (P0)"]
  W1 --> W2["Onda 2: Backend Enxuto, Resiliência & DB"]
  W1 --> W3["Onda 3: Frontend Angular 20, UI/UX & A11y"]
  W2 --> W4["Onda 4: Testes >= 80%, Linters A11y & Playwright E2E"]
  W3 --> W4
  W4 --> W5["Onda 5: Documentação de Domínio, ADRs & Fechamento"]
```

> **Paralelismo permitido:** Após a Onda 1 (contrato de Auth Admin + `GET /api/auth/me/` + RFC 9457 estabilizados), **Onda 2 (Backend)** e **Onda 3 (Frontend)** rodam em paralelo sem conflito de arquivos.

---

## 4. Detalhamento por Onda

### Onda 0 — Saneamento do Harness, CI/CD & DevOps
**Objetivo:** Limpar guias não aplicáveis no manifesto, corrigir `Makefile` e blindar CI/Dockerfile antes de alterar código de produção.
**Dependências:** Nenhuma.

| Task ID | Descrição | Agente / Skill | Arquivos-Alvo | INPUT → OUTPUT → VERIFY |
| :--- | :--- | :--- | :--- | :--- |
| **W0-T1** | Podar guias não aplicáveis (`machine-learning`, `desenvolvimento-desktop`, `testing-desktop`, `desenvolvimento-mobile`, `testing-mobile`, `backlog-executivo`) de `docs/ai/setup-manifest.yaml` e alinhar `AGENTS.md` (Angular 20, Django 5.2, linha `Browser Support:`, `modern-web-guidance@1.0.0`, `accessibility_checker`). | `devops-engineer` · `setup` | `docs/ai/setup-manifest.yaml`, `AGENTS.md` | Manifesto com guias irrelevantes/fail → Manifesto enxuto web fullstack + `AGENTS.md` atualizado → `grep -qi 'Browser Support:' AGENTS.md && grep -q 'modern-web-guidance@1.0.0' AGENTS.md && ! grep -q 'backlog-executivo' docs/ai/setup-manifest.yaml` |
| **W0-T2** | Atualizar `.agents/rules/seguranca-zero-trust.md` (incluir seção `Anti-SSRF`), criar `.pre-commit-config.yaml` (gitleaks + ruff), criar `.github/dependabot.yml` (uv/pip, npm, github-actions) e restaurar `.ai-jail` (`git checkout -- .ai-jail`). | `security-auditor` · `setup-seguranca-zero-trust` | `.agents/rules/seguranca-zero-trust.md`, `.pre-commit-config.yaml`, `.github/dependabot.yml`, `.ai-jail` | `ZT-01/02/04` em skip e `.ai-jail` deletado → Regras e configs ativos → `grep -q 'Anti-SSRF' .agents/rules/seguranca-zero-trust.md && test -f .pre-commit-config.yaml && test -f .github/dependabot.yml && test -f .ai-jail` |
| **W0-T3** | Corrigir `Makefile`: remover targets legados FastAPI/Alembic (`run`, `format`, `test-cov`, `migration`, `migrate`, `migrate-down`, `migrate-history`, `setup-gemini-hook`), unificar `make test` executando backend com `cd backend && DJANGO_SETTINGS_MODULE=config.settings_test uv run pytest --ds=config.settings_test -n auto --cov --cov-fail-under=80` **e** frontend com `cd frontend && npm run test:ci`, e garantir `make openapi` com `DJANGO_SETTINGS_MODULE=config.settings_test`. | `devops-engineer` · `devops-audit` | `Makefile` | Targets quebrados + runner divergente → `Makefile` funcional e isolado do Postgres local → `make lint && make typecheck && make test` |
| **W0-T4** | Fortalecer CI, `.dockerignore` & Dockerfile non-root: adicionar `.github/workflows/backend-ci.yml` em `on.{push,pull_request}.paths`, adicionar `uv run ruff check .` e `uv run lint-imports` em `backend-ci.yml`, adicionar `npm run lint:deps` e `npm run security-audit` em `frontend-ci.yml`. Atualizar `backend/.dockerignore` adicionando `.env*`, `env_vars.yaml`, `certs/`, `*.sqlite3` e `staticfiles/` (evita vazamento de segredos no `COPY . /app/`). Em `backend/Dockerfile`: criar `useradd --create-home appuser`, executar `SECRET_KEY=build-collectstatic-only DATABASE_URL=sqlite:///:memory: python manage.py collectstatic --noinput` durante o build (`RUN`), aplicar `chown -R appuser:appuser /app`, definir `USER appuser` e deixar o `CMD` executando apenas `gunicorn` (sem `collectstatic` em runtime). | `devops-engineer` · `devops-audit` | `.github/workflows/backend-ci.yml`, `.github/workflows/frontend-ci.yml`, `backend/.dockerignore`, `backend/Dockerfile` | CI incompleto + `.dockerignore` vazando `.env*` + container `root` → CI bloqueante + imagem limpa non-root validada em boot → `docker build -t backend-check ./backend && docker run --rm -e SECRET_KEY=ci-smoke -e DATABASE_URL=sqlite:///:memory: backend-check python manage.py check` |

- **Rollback Onda 0:** `git revert` do commit da Onda 0 (zero impacto em runtime ou banco).

---

### Onda 1 — Segurança Zero-Trust (P0 — Crítico em Produção)
**Objetivo:** Fechar vulnerabilidades P0 de autorização (Broken Access Control), XSS armazenado, hardening de `settings.py`/CI e CSP sem risco de lockout admin.
**Dependências:** Onda 0 concluída.

#### Contrato de Autenticação Admin (Fonte Única de Verdade)
- **Configuração (`backend/config/settings.py`):**
  ```python
  ADMIN_EMAILS: set[str] = {
      e.strip().lower()
      for e in os.environ.get("ADMIN_EMAILS", "").split(",")
      if e.strip()
  }
  ```
- **Backend (`backend/config/authentication.py`):** ao validar o ID token Firebase, define:
  ```python
  email = (decoded_token.get("email") or "").strip().lower()
  email_verified = decoded_token.get("email_verified") is True
  is_admin = bool(
      decoded_token.get("admin") is True
      or (email_verified and email in settings.ADMIN_EMAILS)
  )
  ```
  e sincroniza `user.is_staff = is_admin` (persistindo somente quando mudar).
- **Endpoint de Sessão (`backend/config/views.py` *(novo)* → `GET /api/auth/me/`):** requer `IsAuthenticated`; retorna `200 OK` com `{"uid": str, "email": str, "is_admin": bool}`.
- **Permissão (`backend/config/permissions.py`):** `IsPortalAdmin` (herda `BasePermission`, exige `bool(request.user and request.user.is_authenticated and request.user.is_staff)`). Aplicada em mutações (`POST/PUT/PATCH/DELETE`) dos 4 ViewSets, em `/api/blog/users/` (`GET` incluso) e em `UsageStatsView`.
- **Frontend (`AuthService` + `authInterceptor` + `authGuard`):**
  - `AuthService` deriva `isAdmin$: Observable<boolean>` diretamente de `user$` via `distinctUntilChanged((a, b) => a?.uid === b?.uid)` + `switchMap` chamando `GET ${environment.apiUrl}/api/auth/me/` (com `shareReplay({ bufferSize: 1, refCount: true })`), retornando `of(false)` se `!user` ou em erro HTTP.
  - `authInterceptor` (`frontend/src/app/interceptors/auth.interceptor.ts`): não executa `router.navigate(['/login'])` quando `req.url.endsWith('/api/auth/me/')` (deixa o `authGuard` controlar o redirecionamento sem race condition).
  - `authGuard`: retorna `Observable<boolean | UrlTree>` redirecionando para `router.createUrlTree(['/login'])` (não autenticado) ou `router.createUrlTree(['/login'], { queryParams: { reason: 'forbidden' } })` (autenticado sem privilégio admin).
- **Diretivas CSP (`firebase.json` e `frontend/firebase.json`):** compatíveis com Firebase Hosting estático (sem nonces dinâmicos):
  - `default-src 'self'`
  - `script-src 'self' https://apis.google.com https://www.googletagmanager.com`
  - `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com` *(necessário para estilos inline do PrimeNG e Quill em hosting estático)*
  - `font-src 'self' https://fonts.gstatic.com data:`
  - `img-src 'self' data: blob: https://storage.googleapis.com https://firebasestorage.googleapis.com https://*.googleusercontent.com`
  - `connect-src 'self' https://*.run.app https://identitytoolkit.googleapis.com https://securetoken.googleapis.com https://firebasestorage.googleapis.com https://storage.googleapis.com https://formspree.io https://www.google-analytics.com https://*.analytics.google.com https://firebaseinstallations.googleapis.com https://firebase.googleapis.com https://firestore.googleapis.com`
  - `frame-src 'self' https://*.firebaseapp.com https://accounts.google.com`
  - `object-src 'none'; base-uri 'self'; frame-ancestors 'none'`

| Task ID | Descrição | Agente / Skill | Arquivos-Alvo | INPUT → OUTPUT → VERIFY |
| :--- | :--- | :--- | :--- | :--- |
| **W1-T1** | **RBAC Admin no Backend + `/api/auth/me/` + Testes (TDD):** Definir `ADMIN_EMAILS` em `settings.py`, implementar `IsPortalAdmin`, sincronização `is_staff` exigindo `email_verified=True` no fallback de e-mail em `FirebaseAuthentication`, criar `backend/config/views.py` *(novo)* com `AuthMeView` (`GET /api/auth/me/`) em `config/urls.py`, aplicar permissão nos 4 ViewSets (`blog`, `artigos`, `materiais`, `projetos`), atualizar `permission_classes=[permissions.IsAuthenticated, IsPortalAdmin]` no decorator `@action` em `backend/blog/views.py:40` (`/api/blog/users/`) e em `UsageStatsView`. Atualizar testes existentes para cobrir admin (`200/201`), não-admin (`403`) e e-mail não verificado (`403`). | `security-auditor` + `backend-specialist` · `tdd-workflow`, `security-audit` | `backend/config/settings.py`, `backend/config/authentication.py`, `backend/config/permissions.py`, `backend/config/views.py` *(novo)*, `backend/config/urls.py`, `backend/config/usage_stats.py`, `backend/{blog,artigos,materiais,projetos}/views.py`, `backend/{blog,artigos,materiais,projetos,config}/tests.py` | Qualquer usuário Firebase muta dados → Apenas admin verificado muta/lê rotas restritas; `/api/auth/me/` ativo → `cd backend && uv run pytest -k "permission or auth or users"` |
| **W1-T2** | **Sanitização XSS Server-Side (TDD):** Adicionar `nh3` em `backend/pyproject.toml` e criar `backend/config/sanitization.py` *(novo)* (`sanitize_rich_html(html: str) -> str` com allowlist compatível com Quill: tags semânticas, `a[href,target,rel]`, `img[src,alt]`, sem `<script>`, `on*`, `javascript:`). Aplicar nos serializers de `Post.content`, `Artigo.conteudo` e `Projeto.conteudo` com testes de payloads maliciosos. | `security-auditor` + `backend-specialist` · `tdd-workflow`, `security-audit` | `backend/pyproject.toml`, `backend/config/sanitization.py` *(novo)*, `backend/{blog,artigos,projetos}/serializers.py`, `backend/config/tests.py` | HTML bruto sem sanitização → HTML sanitizado server-side com testes XSS → `cd backend && uv run pytest -k "sanitiz or xss"` |
| **W1-T3** | **Hardening de `settings.py`, `settings_test.py`, Cloud Run CI & Git:** Em `backend/config/settings_test.py`, definir `os.environ.setdefault("SECRET_KEY", "test-only-insecure-key")` **antes** de `from .settings import *`. Em `backend/config/settings.py`, remover fallback hardcoded de `SECRET_KEY` (fail-fast com `os.environ["SECRET_KEY"]`), remover `override=True` de `load_dotenv()`, e aplicar `ssl_require=True` **apenas** quando `DATABASE_URL` iniciar com `postgres://` ou `postgresql://` (nunca SQLite). Apontar `DJANGO_SETTINGS_MODULE = "config.settings_test"` em `backend/pyproject.toml` **e** em `.github/workflows/backend-ci.yml:39`. No deploy de `backend-ci.yml`, migrar `--set-env-vars` para `--update-env-vars` usando delimitador alternativo `^@^` (`--update-env-vars "^@^DATABASE_URL=...@ALLOWED_HOSTS=${{ secrets.ALLOWED_HOSTS }}@ADMIN_EMAILS=${{ secrets.ADMIN_EMAILS }}"`) para suportar valores CSV sem quebrar o parser do `gcloud`. Remover `backend/env_vars.yaml` do índice Git (`git rm --cached backend/env_vars.yaml`). | `security-auditor` · `security-audit` | `backend/config/settings_test.py`, `backend/config/settings.py`, `backend/pyproject.toml`, `.github/workflows/backend-ci.yml`, `backend/env_vars.yaml` | Fallback inseguro + `settings_test.py` quebraria no import + `--set-env-vars` destrutivo / CSV quebrando `gcloud` → Fail-fast seguro + `settings_test` intacto + CI seguro com delimitador `^@^` → `cd backend && uv run pytest && uv run ruff check . && ! git ls-files --error-unmatch env_vars.yaml` |
| **W1-T4** | **CSP, `Permissions-Policy`, Hidratação compatível & `authGuard` Admin no Frontend:** Adicionar o bloco CSP explícito (definido acima) e `Permissions-Policy` em `firebase.json` e `frontend/firebase.json`. Em `frontend/src/app/app.config.ts:80`, remover `withEventReplay()` (mantendo `provideClientHydration()`) para eliminar o `<script>` inline `jsaction` incompatível com `script-src` estrito em Firebase Hosting estático. Atualizar `AuthService` (`isAdmin$` derivado de `user$` via `${environment.apiUrl}/api/auth/me/`), `authInterceptor` (sem redirect concorrente em `/api/auth/me/`), `authGuard` (retornando `UrlTree` puro) e `LoginComponent` (exibindo feedback quando `?reason=forbidden`). | `security-auditor` + `frontend-specialist` · `security-audit` | `firebase.json`, `frontend/firebase.json`, `frontend/src/app/app.config.ts`, `frontend/src/app/services/auth.service.ts`, `frontend/src/app/interceptors/auth.interceptor.ts`, `frontend/src/app/guards/auth.guard.ts`, `frontend/src/app/components/login/login.component.{ts,html}` | Guard sem checagem admin + race de redirect + `withEventReplay()` conflitando com CSP → Contrato sincronizado com `/api/auth/me/` + CSP sem erros de console → `cd frontend && npm run test:ci && npm run build && npm run security-audit` |

- **Pré-requisito de Deploy (Zero Lockout):** Cadastrar os GitHub Secrets `ADMIN_EMAILS` (e-mail oficial da proprietária, verificado no Firebase Auth) e `ALLOWED_HOSTS` (domínio do Cloud Run) antes do merge da Onda 1. Com `--update-env-vars`, variáveis pré-existentes no Cloud Run permanecem intactas.
- **Rollback Onda 1:** Reverter revisão no Cloud Run (`gcloud run services update-traffic`) + `firebase hosting:rollback`; zero alteração de schema de banco.

---

### Onda 2 — Backend: Vertical Slices Enxutos, Resiliência Defensiva, Índices & OpenAPI
**Objetivo:** Desacoplar regras de negócio dos `ModelViewSet`s de forma pragmática (YAGNI), blindar clientes externos, adicionar índices padrão nos models e manter OpenAPI 3.1 sincronizado.
**Dependências:** Onda 1 concluída.

| Task ID | Descrição | Agente / Skill | Arquivos-Alvo | INPUT → OUTPUT → VERIFY |
| :--- | :--- | :--- | :--- | :--- |
| **W2-T1** | **Vertical Slices Enxutos (`use_cases.py` + `@transaction.atomic`):** Extrair mutações e regras de escrita dos 4 apps (`blog`, `artigos`, `projetos`, `materiais`) para `<app>/use_cases.py` *(novos)* (funções coesas usando `@transaction.atomic` direto do Django), deixando os `ViewSet`s focados em HTTP/serialização/delegação. Atualizar `import-linter` em `backend/pyproject.toml` para `layers = ["urls | admin", "views", "use_cases | serializers", "models"]` nos 4 apps. | `backend-specialist` · `tdd-workflow`, `architecture-review` | `backend/{blog,artigos,projetos,materiais}/use_cases.py` *(novos)*, `backend/{blog,artigos,projetos,materiais}/views.py`, `backend/pyproject.toml` | ViewSets acoplados diretamente ao ORM → Camada `use_cases` enxuta com `serializers` preservado no contrato → `cd backend && uv run pytest && uv run lint-imports` |
| **W2-T2** | **Resiliência Defensiva em Clientes Externos & Scalar SRI:** Em `backend/config/usage_stats.py`, adicionar `timeout=5.0` nas chamadas GCS, retry seletivo em erros transitórios/5xx com backoff+jitter e circuit breaker simples em memória com fallback seguro. Em `backend/config/management/commands/wait_for_db.py`, substituir loop infinito por `max_retries=30` + backoff exponencial + `CommandError` ao esgotar. Configurar `CACHES` explícito em `settings.py`. Em `backend/templates/scalar.html`, **pinar versão exata** (`@scalar/api-reference@1.28.11`) e adicionar `integrity="sha384-..."` + `crossorigin="anonymous"`. | `backend-specialist` · `setup-resiliencia-defensiva` | `backend/config/usage_stats.py`, `backend/config/management/commands/wait_for_db.py`, `backend/config/settings.py`, `backend/templates/scalar.html`, `backend/config/tests.py` | Clientes sem timeout/limite + CDN unpinned sem SRI → Timeouts, backoff+jitter, circuit breaker e Scalar pinado com SRI → `cd backend && uv run pytest -k "usage_stats or wait_for_db or scalar"` |
| **W2-T3** | **Índices Django Padrão & OpenAPI Sync:** Adicionar `Meta.indexes` nos models (`-published_date`, `category` em `Post`; `-data_publicacao` em `Artigo`; `-data_realizacao`, `tipo` em `Projeto`; `category` em `Material`) com migrações padrão Django (100% compatível com SQLite nos testes e instantâneo em Postgres para tabelas de portfólio). Regenerar `docs/api/openapi.json` incluindo `/api/auth/me/`. | `database-architect` + `backend-specialist` · `database-design`, `setup-scalar-openapi` | `backend/{blog,artigos,projetos,materiais}/models.py`, `backend/*/migrations/*.py`, `docs/api/openapi.json` | Queries sem índice explícito + OpenAPI desatualizado → Índices criados + `openapi.json` sincronizado → `(cd backend && uv run python manage.py migrate --check) && make openapi` |

- **Rollback Onda 2:** `git revert` + `(cd backend && uv run python manage.py migrate <app> <prev_migration>)` (índices são aditivos — zero perda de dados).

---

### Onda 3 — Frontend: Arquitetura Angular 20, UI/UX, 3 Temas, A11y & SEO/CWV
**Objetivo:** Modernizar o frontend *in-place* (preservando o visual editorial atual no tema Light padrão), eliminando bundle bloat, corrigindo violações WCAG 2.2 e adicionando resiliência HTTP.
**Dependências:** Onda 1 concluída (pode rodar em paralelo com a Onda 2).

| Task ID | Descrição | Agente / Skill | Arquivos-Alvo | INPUT → OUTPUT → VERIFY |
| :--- | :--- | :--- | :--- | :--- |
| **W3-T1** | **Lazy Loading, Quill CSS via Assets (imune a `outputHashing`) & CWV:** Converter todas as 24 rotas de componente (+ wildcard) de `app.routes.ts` para `loadComponent` (removendo import órfão `PostList`). Em `frontend/angular.json`, remover `node_modules/quill/dist/quill.snow.css` de `styles` e copiá-lo via `assets`: `{ "glob": "quill.snow.css", "input": "node_modules/quill/dist", "output": "assets/quill" }` (imune a `outputHashing: "all"` e rewrite do Firebase Hosting). Criar `QuillStyleLoaderService` *(novo)* usando `isPlatformBrowser(PLATFORM_ID)` + `DOCUMENT` (seguro em SSR/prerender e TestBed) para injetar `<link rel="stylesheet" href="assets/quill/quill.snow.css">` uma única vez ao montar editores (`post-create`, `artigo-create`, `projeto-create`). Aplicar `NgOptimizedImage` (`ngSrc`) e `width`/`height` explícitos na imagem hero em `home.html`. Ajustar budgets em `angular.json` (`initial` warning `750kB`, error `1.2MB`). | `frontend-specialist` · `performance-profiling` | `frontend/src/app/app.routes.ts`, `frontend/angular.json`, `frontend/src/app/services/quill-style-loader.service.ts` *(novo)*, `frontend/src/app/components/{post-create,artigo-create,projeto-create}/*.ts`, `frontend/src/app/components/home/home.html` | 24 rotas eager + Quill CSS no bundle inicial → Lazy chunks + `assets/quill/quill.snow.css` sob demanda + SSG dentro do budget → `cd frontend && npm run build && test -f dist/jornalismo-angular/browser/assets/quill/quill.snow.css` |
| **W3-T2a** | **Infraestrutura HTTP & Parser RFC 9457:** Criar `resilienceInterceptor` *(novo)* (`timeout(10000)` + `retry` com jitter apenas em `GET` 5xx) e `ProblemDetailsParser` *(novo)* para formatar erros RFC 9457; registrar o interceptor em `app.config.ts`. | `frontend-specialist` · `clean-code` | `frontend/src/app/interceptors/resilience.interceptor.ts` *(novo)*, `frontend/src/app/utils/problem-details.ts` *(novo)*, `frontend/src/app/app.config.ts` | Sem timeout/retry nem parser RFC 9457 → Resiliência HTTP e parser central testados → `cd frontend && npm run typecheck && npm run test:ci` |
| **W3-T2b** | **`OnPush`, `signal()` & `takeUntilDestroyed()` nos Componentes Públicos:** Aplicar `ChangeDetectionStrategy.OnPush`, `rxResource`/`takeUntilDestroyed()` e migrar propriedades mutáveis atualizadas em `subscribe()`, `setTimeout()` ou `async/await` (ex.: `isLoadingPosts`, `isToastVisible`, `emailCopied`, `isSubmittingContact`, `contactFeedback`) para `signal()` (ou `ChangeDetectorRef.markForCheck()`) em `home`, `artigos`, `materiais`, `projetos`, `post-list`, `post-detail`, `projeto-detail`. | `frontend-specialist` · `clean-code` | `frontend/src/app/components/{home,artigos,materiais,projetos,post-list,post-detail,projeto-detail}/*.ts` | Subscriptions sem cleanup + flags mutáveis que congelariam em `OnPush` → `OnPush` + `signal()` + lifecycle seguro nas páginas públicas → `cd frontend && npm run typecheck && npm run test:ci` |
| **W3-T2c** | **`OnPush`, `signal()`, `takeUntilDestroyed()` & RFC 9457 nos Componentes Admin:** Aplicar `ChangeDetectionStrategy.OnPush`, migrar flags mutáveis de loading/feedback para `signal()` (ou `markForCheck()`), aplicar `takeUntilDestroyed()` e `ProblemDetailsParser` em `admin-dashboard`, `admin-post-list`, `admin-artigo-list`, `admin-projeto-list`, `material-list`, `post-create`, `artigo-create`, `projeto-create`, `material-create`. | `frontend-specialist` · `clean-code` | `frontend/src/app/components/{admin-dashboard,admin-post-list,admin-artigo-list,admin-projeto-list,material-list,post-create,artigo-create,projeto-create,material-create}/*.ts` | Erro JSON cru + Default CD no admin → `OnPush` + `signal()` + mensagens RFC 9457 amigáveis → `cd frontend && npm run typecheck && npm run test:ci` |
| **W3-T3** | **Acessibilidade WCAG 2.2 (Landmarks, Estados & Formulários):** Remover os **17 `<main>` duplicados** (mantendo `<main>` apenas em `app.html`, trocando os internos por `<section>`/`<article>`): `admin-dashboard.html`, `admin-post-list.html`, `admin-artigo-list.html`, `admin-projeto-list.html`, `material-list.html`, `artigos.html`, `materiais.html`, `projetos.html`, `contato.html`, `login.component.html`, `projeto-detail.html`, `blog.html`, `projeto-tcc.html`, `post-create.html`, `artigo-create.html`, `projeto-create.html`, `material-create.html`. Implementar estados explícitos **Loading / Empty / Error** em `artigos`, `materiais`, `projetos`, `projeto-detail`, `admin-dashboard` e listagens admin. Adicionar `aria-invalid` e `aria-describedby` nos formulários de contato (`home.html`, `contato.html`). | `frontend-specialist` · `design-review`, `a11y-debugging` | Os 17 templates listados acima + `frontend/src/app/components/home/home.html` | 17 `<main>` aninhados + erros caindo em `@empty` → 1 `<main>` por rota + 3 estados explícitos + formulários acessíveis → `cd frontend && npm run test:ci && npm run build` |
| **W3-T4** | **3 Temas, Liquid Glass Fallback & Responsividade Moderna:** Implementar 3 temas via `[data-theme="light" | "dark" | "high-contrast"]` no `<html>` (Light editorial atual como padrão), atualizar `<meta name="color-scheme" content="light dark">` em `index.html`, configurar `darkModeSelector: '[data-theme="dark"]'` e tokens escuros reais em `colorScheme.dark` no `app.config.ts`, e adicionar suporte a `prefers-contrast: more`. Adicionar `@media (prefers-reduced-transparency: reduce)` nos blocos com `backdrop-filter` em `styles.css` (fecha `GLASS-02`). Substituir `80vh`/`85vh` por `dvh`/`svh`; elevar `.admin-icon-btn` para `44px x 44px`; aplicar **Container Queries** (`container-type: inline-size`) + `scope="col"` nas tabelas admin (modo card em `< 700px`). | `frontend-specialist` · `responsive-web-design`, `liquid-glass-review`, `table-review` | `frontend/src/styles.css`, `frontend/src/index.html`, `frontend/src/app/app.config.ts`, `frontend/src/app/components/{artigos,materiais,admin-dashboard,admin-post-list,admin-artigo-list,admin-projeto-list,material-list}/*` | 1 tema + sem `prefers-reduced-transparency` + alvos 40px + tabelas só scroll → 3 temas WCAG 2.2 + `GLASS-02` pass + Container Queries → `grep -rq 'prefers-reduced-transparency' frontend/src/ && cd frontend && npm run build` |
| **W3-T5** | **Consistência SEO / GEO (`SeoService`, `llms.txt` & `llms-full.txt`):** Em `seo.service.ts`, marcar o `<script type="application/ld+json">` dinâmico com `data-seo-dynamic="article"` e remover **apenas** `script[type="application/ld+json"][data-seo-dynamic="article"]` ao navegar para rotas não-artigo (preservando o `@graph` estático de `index.html`). Unificar ID Lattes oficial `5526357506410764` (`https://lattes.cnpq.br/5526357506410764`, confirmado pela seção Sobre Mim em `home.ts:101-102`) em `index.html`, `public/llms.txt` e `public/llms-full.txt`; atualizar `Angular 20` em `public/llms-full.txt`; remover `/blog` inexistente de `public/llms.txt` e `public/llms-full.txt`. | `frontend-specialist` · `seo-aeo-geo` | `frontend/src/app/services/seo.service.ts`, `frontend/src/index.html`, `frontend/public/llms.txt`, `frontend/public/llms-full.txt` | JSON-LD residual + Lattes divergente + `/blog` 404 → JSON-LD isolado + SEO/GEO 100% consistente → `cd frontend && npm run test:ci && npm run build` |

- **Rollback Onda 3:** `firebase hosting:rollback` (instantâneo; build estático versionado).

---

### Onda 4 — Pirâmide de Testes (`>= 80%`), Linters A11y & Playwright E2E
**Objetivo:** Consolidar cobertura `>= 80%` em backend e frontend, ativar ESLint a11y + Stylelint (`UI-04`/`UI-06`) e construir a suíte Playwright E2E + `@axe-core/playwright` (`UI-05`) funcional no CI sem backend.
**Dependências:** Ondas 2 e 3 concluídas.

| Task ID | Descrição | Agente / Skill | Arquivos-Alvo | INPUT → OUTPUT → VERIFY |
| :--- | :--- | :--- | :--- | :--- |
| **W4-T1** | **Pirâmide Backend (`tests/{unit,integration,e2e}`):** Estruturar testes unitários dos `use_cases` e sanitizador em `backend/tests/unit/`, testes de integração HTTP/ORM (RBAC 403, `/api/auth/me/`, XSS, RFC 9457, `/livez`, `/readyz`) em `backend/tests/integration/` e smoke E2E em `backend/tests/e2e/` usando markers pytest. | `test-engineer` · `testing-patterns`, `setup-testing-backend` | `backend/tests/{unit,integration,e2e}/**`, `backend/tests/conftest.py` | Pastas `.gitkeep` vazias → Pirâmide completa com markers `unit`/`integration`/`e2e` → `cd backend && uv run pytest -n auto --cov --cov-fail-under=80` |
| **W4-T2** | **Cobertura Frontend `>= 80%` (incluindo `branches`):** Criar specs para os 4 arquivos críticos sem teste (`app.spec.ts`, `auth.service.spec.ts`, `auth.interceptor.spec.ts`, `admin.service.spec.ts`) + `resilience.interceptor.spec.ts`, remover `dummy.spec.ts` e elevar `branches` de `65` para `80` em `karma.conf.js`. | `test-engineer` · `setup-testing-frontend` | `frontend/karma.conf.js`, `frontend/src/app/app.spec.ts` *(novo)*, `frontend/src/app/services/{auth,admin}.service.spec.ts` *(novos)*, `frontend/src/app/interceptors/{auth,resilience}.interceptor.spec.ts` *(novos)* | `branches: 65%` + 4 arquivos sem spec → Todos thresholds `>= 80%` passando → `cd frontend && npm run test:ci` |
| **W4-T3** | **ESLint Template A11y & Stylelint (`UI-04`, `UI-06`):** Instalar `eslint`, `@angular-eslint/eslint-plugin-template`, `stylelint` e `stylelint-config-standard`; adicionar scripts `lint` e `lint:css` em `frontend/package.json` e integrá-los no `frontend-ci.yml`. | `frontend-specialist` · `setup-design-universal-acessibilidade` | `frontend/package.json`, `frontend/eslint.config.mjs` *(novo)*, `frontend/.stylelintrc.json` *(novo)*, `.github/workflows/frontend-ci.yml` | `UI-04`/`UI-06` em warn → Lint de templates a11y + CSS bloqueante no CI → `cd frontend && npm run lint && npm run lint:css` |
| **W4-T4** | **Playwright E2E + `@axe-core/playwright` + `webServer` + API Mocks + Deploy Gate (`UI-05`):** Instalar `@axe-core/playwright`, configurar `webServer: { command: 'npm start', url: 'http://localhost:4200', timeout: 120_000, reuseExistingServer: !process.env['CI'] }` em `frontend/playwright.config.ts`, adicionar script `e2e` em `frontend/package.json` e criar specs determinísticos em `frontend/e2e/` usando `page.route('**/api/**', ...)` (para rodar no `frontend-ci.yml` sem backend Django) cobrindo navegação pública, estados de erro/vazio, troca de tema, proteção de `/admin` (redirect `/login`) e auditoria `AxeBuilder` WCAG 2.2 AA sem violações críticas/sérias. Em `.github/workflows/frontend-ci.yml`, separar o deploy no Firebase Hosting em um job `deploy` com `needs: [build, e2e]` para bloquear produção se E2E/a11y falhar. | `test-engineer` · `webapp-testing`, `a11y-debugging` | `frontend/package.json`, `frontend/playwright.config.ts`, `frontend/e2e/*.spec.ts` *(novos)*, `.github/workflows/frontend-ci.yml` | `frontend/e2e/` vazio + deploy sem depender de E2E → Suíte E2E + axe-core determinística bloqueando deploy em produção → `cd frontend && npm run e2e` |

- **Rollback Onda 4:** `git revert` (apenas testes e linters; zero impacto em produção).

---

### Onda 5 — Documentação de Domínio, ADRs, System Design & Fechamento
**Objetivo:** Sincronizar documentação viva (enxuta, sem prosa inflada), validar scripts de governança e atualizar `CHANGELOG.md` + grafo Graphify.
**Dependências:** Onda 4 concluída.

| Task ID | Descrição | Agente / Skill | Arquivos-Alvo | INPUT → OUTPUT → VERIFY |
| :--- | :--- | :--- | :--- | :--- |
| **W5-T1** | **Documentação de Domínios (`docs/domains/`):** Criar `overview.md`, `business-rules.md` e `tech-design.md` ultra-enxutos (`<= 40` linhas/arquivo, apenas fatos + cabeçalhos exigidos por `validate_domains.py`) para `blog`, `artigos`, `projetos` e `materiais`; atualizar `docs/domains/glossary.md` com o vocabulário real do portal. | `doc-updater` · `code-documentar`, `setup-domain-documentation-standards` | `docs/domains/{blog,artigos,projetos,materiais}/*.md` *(novos)*, `docs/domains/glossary.md` | Apenas `_template` + glossário genérico → 4 domínios documentados e validados → `python3 .agents/scripts/domains/validate_domains.py` |
| **W5-T2** | **ADRs & Arquitetura Viva:** Criar ADRs (0002) RBAC Admin Firebase + `/api/auth/me/` + Sanitização XSS `nh3`, e (0003) Lazy Loading + Quill CSS via Assets + 3 Temas; regerar `docs/adrs/README.md`. Completar seções 3–4 de `docs/architecture/system-design.md` e atualizar `docs/architecture/system-overview.md` + `docs/database/database-schema.md`. | `architect` · `setup-padrao-criacao-adrs`, `db-documentar` | `docs/adrs/0002-*.md` *(novo)*, `docs/adrs/0003-*.md` *(novo)*, `docs/adrs/README.md`, `docs/architecture/*.md`, `docs/database/database-schema.md` | Índice ADR vazio + docs desatualizados → ADRs e arquitetura 100% válidos → `python3 .agents/scripts/adr/generate_adr_index.py && python3 .agents/scripts/adr/validate_adrs.py` |
| **W5-T3** | **Verificação Final, SemVer & Grafo:** Rodar verificação completa (`verify_hooks.py`, `setup-manifest.yaml` sem `fail`/`partial`), atualizar `CHANGELOG.md` (SemVer) e atualizar o grafo Graphify (`graphify update .`). | `orchestrator` · `verification-before-completion`, `commit-e-documentar` | `CHANGELOG.md`, `docs/ai/setup-manifest.yaml` | Mudanças pendentes de fechamento → Evidência completa verde + `CHANGELOG.md` + grafo atualizado → `python3 .agents/scripts/harness/verify_hooks.py && graphify update . && graphify query "config" --graph graphify-out/graph.json` |

- **Rollback Onda 5:** `git revert` (apenas documentação).

---

## 5. Registro de Correções da Auditoria Cega EGM (`goldfish-critic`)

- **Rodada 1 (`82/100 REJECTED` → v2):** corrigidos `--update-env-vars` Cloud Run, contrato único Auth `/api/auth/me/`, `backend/Dockerfile` non-root, `ssl_require` apenas Postgres, Scalar pinado + SRI, Playwright `webServer`, comandos `VERIFY` (`make openapi`, `--cov`) e corte YAGNI (`UnitOfWork`/`AddIndexConcurrently`/`backlog-executivo`).
- **Rodada 2 (`54/100 CHANGES_REQUIRED` → v3):**
  1. `settings_test.py`: `os.environ.setdefault("SECRET_KEY", ...)` **antes** de `from .settings import *`, e `backend-ci.yml:39` atualizado para `DJANGO_SETTINGS_MODULE: config.settings_test`.
  2. `FirebaseAuthentication`: exigido `email_verified=True` no fallback `ADMIN_EMAILS`; parsing CSV documentado em `settings.py`; `backend/config/views.py` marcado como *(novo)*.
  3. Quill CSS: copiado via `assets/quill/quill.snow.css` em `angular.json` (imune a `outputHashing: "all"`).
  4. `backend/Dockerfile`: estratégia única (`collectstatic` no build + `CMD` só `gunicorn`) e `VERIFY` com `python manage.py check`.
  5. `AuthService` + `authInterceptor` + CSP: `${environment.apiUrl}/api/auth/me/`, `isAdmin$` derivado de `user$` por `uid`, sem redirect concorrente no interceptor, e diretivas CSP explícitas para Firebase Hosting estático.
  6. `import-linter`: mantido `serializers` em `layers = ["urls | admin", "views", "use_cases | serializers", "models"]`.
  7. `W3-T2` fatiada em `W3-T2a` / `W3-T2b` / `W3-T2c`; `W4-T4` com `webServer.command` + mocks `page.route('**/api/**', ...)`; `W0-T3` alinhando `make test` para `uv run pytest`; `W3-T5` com default explícito para Lattes e `/blog`.
- **Rodada 3 (`38/100 CHANGES_REQUIRED` → v4):**
  1. `W0-T3`: `DJANGO_SETTINGS_MODULE=config.settings_test` explícito no `Makefile` (sem dependência temporal da Onda 1) mantendo `cd frontend && npm run test:ci` em `make test`.
  2. `W0-T4`: adicionado `backend/.dockerignore` (`.env*`, `env_vars.yaml`, `certs/`, `*.sqlite3`, `staticfiles/`).
  3. `W1-T4`: CSP completada para Firebase Analytics (`googletagmanager.com`, `google-analytics.com`), Installations e Firestore ativos em `app.config.ts`.
  4. `W3-T1`: `QuillStyleLoaderService` com guarda `isPlatformBrowser(PLATFORM_ID)` + `DOCUMENT` e `VERIFY` corrigido para `dist/jornalismo-angular/browser/assets/quill/quill.snow.css`.
  5. `W3-T5`: incluído `frontend/public/llms-full.txt` (Lattes, Angular 20, `/blog`).
  6. `W5-T1` / `W5-T3`: teto `<= 40` linhas/arquivo em `docs/domains/` e substituição de `.claude/rebuild-graph.sh` (inexistente) por `graphify update .`.
- **Rodada 4 (`28/100 CHANGES_REQUIRED`, Gate 3 `PASS` → v5):**
  1. `W1-T3`: delimitador `^@^` no `gcloud run deploy --update-env-vars` para suportar CSV em `ALLOWED_HOSTS`/`ADMIN_EMAILS`.
  2. `W1-T4`: removido `withEventReplay()` em `app.config.ts:80` para eliminar script inline `jsaction` incompatível com CSP estrito em Firebase Hosting.
  3. `W3-T2b`/`W3-T2c`: exigida migração de propriedades mutáveis para `signal()` (ou `markForCheck()`) ao ativar `OnPush`.
  4. `W4-T4`: deploy do `frontend-ci.yml` separado em job com `needs: [build, e2e]`.
  5. `W1-T1`/`W0-T3`: atualizado `@action` em `backend/blog/views.py:40` e `--ds=config.settings_test` no `Makefile`.

---

## 6. Phase X: Checklist de Verificação Final (Gate de Conclusão)

- [ ] **Onda 0:** `setup-manifest.yaml` sem `fail`/`partial` nos guias aplicáveis; `Makefile`, CI e boot non-root do `backend/Dockerfile` verdes.
- [ ] **Onda 1:** Testes RBAC (`403` para não-admin e e-mail não verificado, `/api/auth/me/`) e XSS (`nh3`) passando; `gitleaks` + `security-audit` limpos; CSP validado sem erros de console.
- [ ] **Onda 2:** `uv run lint-imports`, `uv run ruff check .`, `uv run ty check`, `uv run pytest --cov --cov-fail-under=80`, `migrate --check` e `make openapi` verdes.
- [ ] **Onda 3:** `npm run build` (SSG) dentro dos novos budgets + `assets/quill/quill.snow.css` presente; 1 `<main>` por rota; 3 temas + `prefers-reduced-transparency` + Container Queries validados.
- [ ] **Onda 4:** `npm run test:ci` (`>= 80%` inclusive branches), `npm run lint`, `npm run lint:css` e `npm run e2e` (Playwright `webServer` + mocks + `axe-core`) verdes.
- [ ] **Onda 5:** `validate_domains.py`, `validate_adrs.py`, `verify_hooks.py`, `CHANGELOG.md` e `graphify update .` executados com sucesso.
