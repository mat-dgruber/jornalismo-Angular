# Sessão — 2027-01-01 (Ajuste Visual da Capa de Vídeo)

## Alterações
- `frontend/src/app/components/video-card/video-card.ts`: faz upgrade automático de `hqdefault.jpg` (4:3 com barras pretas) para `mqdefault.jpg` (16:9 nativo do YouTube).
- `frontend/src/app/components/video-card/video-card.html`: substitui `pi-play-circle` por SVG inline `▶`, usa `resolvedCoverUrl()` e marca classe `is-vertical` em Shorts/Reels.
- `frontend/src/app/components/video-card/video-card.css`: usa `object-position: center` em horizontais (`top center` apenas em verticais), mostra o play no hover/foco e alinha badge/CTA à paleta plum editorial.

## Validação
- `cd frontend && ./node_modules/.bin/tsc --noEmit` → 0 erros.
- Rebuild do container `jornalismo-frontend` → concluído e validado em `http://localhost:4200`.
