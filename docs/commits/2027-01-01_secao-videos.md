# Sessão de Desenvolvimento — 2027-01-01 (Seção Vídeos & Aparições)

## Resumo Executivo
Implementação completa da nova seção **Vídeos & Aparições** (YouTube e Instagram) no portal **Maria Izabela | Comunicação, Jornalismo & Teologia**, cobrindo design via `/brainstorm` + spec blindada (`/plan-criticize` + `@goldfish-critic`), novo app Django `videos`, rotas e páginas públicas/admin no Angular 20 e integração na Home.

## Spec & Decisões Arquiteturais
- **Spec v2 blindada:** `docs/ai/specs/2027-01-01-secao-videos-design.md` (Risk Score `/plan-criticize`: 5/100 — 🟢 BAIXO).
- **Estratégia de thumbnail:** YouTube usa apenas URL externa estável (`0 KB` storage); Instagram tenta baixar `og:image` e converter para WebP — se falhar, salva **sem capa** (placeholder + aviso, sem persistir URL assinada/expirável).
- **Segurança Zero-Trust (SSRF):** allowlist estrita com sufixo com ponto (`.cdninstagram.com`, `.fbcdn.net`), IP pinning pós-resolução DNS (anti-DNS Rebinding), bloqueio de IPs privados/loopback/link-local/reserved/unspecified, oEmbed reconstruído apenas do `VIDEO_ID`, detecção de login wall do Instagram e throttle `15/min` em `preview-metadata`.
- **Contratos & UX:** descrição em texto plano (`textarea`), `url_video` normalizada única (preservando `?t=` no YouTube), card uniforme `aspect-video` (16:9) com `object-cover object-top` + badge `Short`/`Reel`, abertura em nova aba (`rel="noopener noreferrer"`), `alt=""` na thumbnail e `aria-pressed` nos filtros.

## Micro-Commits da Sessão
1. `docs(spec): add videos and appearances design spec` — `docs/ai/specs/2027-01-01-secao-videos-design.md` e `BACKLOG.md`
2. `feat(videos): add videos backend app with SSRF-safe preview and tests` — `backend/videos/`, `backend/config/settings.py`, `backend/config/urls.py`, `backend/pyproject.toml`
3. `feat(videos): add videos service, routes, public and admin pages` — `frontend/src/app/services/videos.service.ts`, `video-card`, `videos`, `admin-video-list`, `video-create`, `app.routes.ts`, `app.routes.server.ts`, `admin-dashboard.html`, `home.*`
4. `docs(commits): record videos feature session` — `docs/commits/2027-01-01_secao-videos.md`

## Evidências de Validação
- `cd backend && .venv/bin/ruff check videos` → **All checks passed!**
- `cd backend && .venv/bin/lint-imports` → **Camadas por modulo (ddd-pragmatico) KEPT** (68 files, 45 dependencies)
- `cd backend && .venv/bin/python manage.py test videos --settings=config.settings_test` → **17/17 OK** (0.613s)
- `cd frontend && ./node_modules/.bin/tsc --noEmit` → **0 erros**
- `cd frontend && ./node_modules/.bin/ng build` → **Exit code 0**, 7 rotas estáticas prerenderizadas

## Próximos Passos
- Aplicar migration no banco de produção: `cd backend && .venv/bin/python manage.py migrate videos`
- Realizar bump SemVer (`minor`) antes do push para `main` caso o hook `verify-semver` exija, ou usar `git_branch_ci_radar.py --bump-semver auto`.
