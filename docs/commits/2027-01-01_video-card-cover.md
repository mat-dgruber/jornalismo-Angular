# Sessão — 2027-01-01 (Ajuste Visual da Capa de Vídeo)

## Alterações
- `frontend/src/app/components/video-card/video-card.ts`: faz upgrade automático de `hqdefault.jpg` (4:3 com barras pretas) para `mqdefault.jpg` (16:9 nativo do YouTube).
- `frontend/src/app/components/video-card/video-card.html`: substitui `pi-play-circle` por SVG inline `▶`, usa `resolvedCoverUrl()` e marca classe `is-vertical` em Shorts/Reels.
- `frontend/src/app/components/video-card/video-card.css`: usa `object-position: center` em horizontais (`top center` apenas em verticais), mostra o play no hover/foco e alinha badge/CTA à paleta plum editorial.

## Validação
- `cd frontend && ./node_modules/.bin/tsc --noEmit` → 0 erros.
- Rebuild do container `jornalismo-frontend` → concluído e validado em `http://localhost:4200`.

## Materiais, Toast Global & Tela de Sucesso
- `backend/materiais/models.py` + `migrations/0005_alter_material_name.py`: `Material.name` aumentado de `50` para `200` caracteres.
- `frontend/src/app/app.config.ts`, `app.ts`, `app.html`, `resilience.interceptor.ts`: Toast global PrimeNG (`<p-toast>`) exibindo mensagens legíveis (`extractProblemMessage`) para erros `4xx`/`5xx`/rede/timeout em todas as telas.
- `frontend/src/app/interceptors/auth.interceptor.ts`: `idToken(auth)` envolvido em `runInInjectionContext(...)` (elimina warning do AngularFire).
- `frontend/nginx.conf`: retorna `404` real para assets `.js`/`.css`/imagens ausentes e `Cache-Control: no-cache` em `index.html`.
- `frontend/src/app/components/material-create/*`: preview ao vivo do card de Material + `extractProblemMessage` no erro.
- `frontend/src/app/components/feedback-success/*`: redesenho centralizado na paleta roxa/lilás/plum editorial.

## Evidências
- `cd backend && .venv/bin/ty check && .venv/bin/ruff check materiais` → All checks passed!
- `cd frontend && ./node_modules/.bin/tsc --noEmit` → 0 erros.
- `cd frontend && npm run test:ci` → 161/161 SUCCESS (`Statements 85.11%` | `Branches 65.03%` | `Functions 82.62%` | `Lines 84.46%`).
