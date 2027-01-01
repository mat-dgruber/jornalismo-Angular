# Spec de Design (v2 Blindada) — Seção de Vídeos & Aparições

- **Data:** 2027-01-01
- **Status:** Blindada após `/plan-criticize` + `@goldfish-critic` — pronta para plano de implementação e execução
- **Escopo:** Backend (Django 5 + DRF) + Frontend (Angular 20 Standalone)
- **Governança de artefatos:** `docs/ai/specs/` (design) e `docs/ai/plans/` (implementação)

---

## 1. Contexto, Requisitos e Restrições

Adicionar ao portal **Maria Izabela | Comunicação, Jornalismo & Teologia** uma seção de **Vídeos & Aparições** (entrevistas, reportagens em TV, podcasts, Reels/Shorts) em que a usuária aparece.

### Requisitos confirmados
1. **Plataformas iniciais:** YouTube (`youtube.com`, `youtu.be`, `shorts`) e Instagram (`instagram.com/reel/...`, `instagram.com/p/...`).
2. **Ação ao clicar no vídeo:** abrir o link original em **nova aba** (`target="_blank" rel="noopener noreferrer"`), sem embeds/iframes.
3. **Estratégia de thumbnail (storage enxuto):**
   - **YouTube:** salvar apenas a **URL externa** (`i.ytimg.com` é estável e permanente; custo de storage = 0 KB).
   - **Instagram:** tentar baixar automaticamente a `og:image` no backend e converter para **WebP** via `config.image_utils.convert_image_field_to_webp` (reaproveitando o `STORAGES` configurado em `backend/config/settings.py`).
   - **Regra anti-link-quebrado:** **NUNCA** persistir `thumbnail_url` assinada/expirável do Instagram no banco. Se o download WebP falhar, **salvar sem capa** (`imagem=None`, `thumbnail_url=None`), exibir placeholder visual elegante no site e retornar aviso no admin permitindo upload manual depois.
4. **Descrição:** **texto plano** (`textarea` simples, sem HTML rico) escrito manualmente pela usuária para explicar o que fez/participou.
5. **Unicidade:** bloquear cadastro duplicado do mesmo vídeo comparando `url_video` **normalizada** (`UniqueConstraint`).
6. **Vitrine pública:** seção **"Vídeos & Aparições"** na `Home` (até 4 itens) + página dedicada **`/videos`** com filtros combináveis por **Plataforma** (`YouTube` / `Instagram`) e **Papel** (`Entrevistada`, `Repórter`, etc.).
7. **Layout de card vertical (Reels/Shorts):** manter grid uniforme **`aspect-video` (16:9)** com `object-cover object-top` + badge discreto `"Short"` / `"Reel"`.

### Restrições Técnicas & Trade-offs
- **Infraestrutura:** Backend Django 5 + DRF (Cloud Run); Frontend Angular 20 SSG (Firebase Hosting).
- **Orçamento:** timeout externo de `5s`, leitura máxima de HTML de `512 KB`, imagem baixada/enviada ≤ `5 MB` (convertida para WebP), zero novas dependências pagas ou SDKs de terceiros (oEmbed público + stdlib/Pillow já instalados).
- **Alternativa Lean descartada:** cadastro 100% manual exigiria copiar título e capa toda vez para YouTube; oEmbed/OG com fallback mantém complexidade baixa e reduz fricção real da usuária.
- **Mídia em produção:** reutiliza exatamente o mesmo `STORAGES` / `ImageField` já adotado por `projetos`, `blog`, `artigos` e `materiais` (`backend/config/settings.py`).

---

## 2. Arquitetura Backend — novo app `backend/videos/`

Segue exatamente a estrutura de `backend/projetos/` (`models.py`, `serializers.py`, `use_cases.py`, `views.py`, `urls.py`, `admin.py`, `tests.py`), reutilizando:
- `config.image_utils.convert_image_field_to_webp`
- `config.slug_utils.generate_unique_slug`
- `config.permissions.IsPortalAdmin`, `config.permissions.IsUnderUsageLimit`

### 2.1 Modelo `Video`
| Campo | Tipo | Regras |
| :--- | :--- | :--- |
| `titulo` | `CharField(200)` | Obrigatório; preenchido automaticamente (editável) |
| `descricao` | `TextField` | Obrigatório; **texto plano** (escapado na renderização Angular) |
| `url_video` | `URLField(max_length=500, unique=True)` | Obrigatório; armazenado **normalizado** |
| `plataforma` | `CharField(20)` | Choices: `youtube`, `instagram` (derivado da URL) |
| `formato` | `CharField(20)` | Choices: `horizontal` (16:9), `vertical` (9:16 — Shorts/Reels) |
| `thumbnail_url` | `URLField(max_length=500, blank=True, null=True)` | Somente URLs estáveis do **YouTube**; sempre `None` para Instagram |
| `imagem` | `ImageField(upload_to='videos/', blank=True, null=True)` | WebP local (Instagram baixado ou capa customizada manual) |
| `canal_veiculo` | `CharField(120, blank=True)` | Ex.: canal do YouTube ou veículo de TV/podcast |
| `papel` | `CharField(80, blank=True)` | Ex.: `Entrevistada`, `Apresentadora`, `Repórter`, `Painelista` |
| `data_aparicao` | `DateField` | Obrigatória no `POST`; data real da participação |
| `destaque` | `BooleanField(default=False)` | Prioridade na seção da Home |
| `slug` | `SlugField(255, unique=True, blank=True)` | Via `generate_unique_slug(Video, self.titulo, pk=self.pk)` |
| `created_at` / `updated_at` | `DateTimeField` | Auditoria |

**Ordenação padrão:** `['-destaque', '-data_aparicao', '-created_at']` para Home e `['-data_aparicao', '-created_at']` na listagem geral `/videos` (com `?ordering=` ou query param `?destaque=true`).
**Índices:** `['-data_aparicao', '-created_at']`, `['plataforma']`, `['destaque', '-data_aparicao']`, `['papel']`.
**Campo computado no serializer:** `capa_url` → retorna `imagem.url` (se existir) ou `thumbnail_url` (ou `None`).

### 2.2 Normalização de URL (`backend/videos/url_utils.py`)
- Aceita apenas esquema `https://` e domínios da allowlist (`youtube.com`, `www.youtube.com`, `m.youtube.com`, `youtu.be`, `instagram.com`, `www.instagram.com`).
- **YouTube:** extrai `VIDEO_ID` de `watch?v=`, `youtu.be/`, `/shorts/`, `/live/`.
  - Preserva **apenas** `?t=` / `&t=` (timestamp relevante de entrevistas longas); remove parâmetros de tracking (`si`, `feature`, `utm_*`, etc.).
  - Forma canônica: `https://www.youtube.com/watch?v=<ID>` (ou `https://www.youtube.com/shorts/<ID>` para Shorts; `+ &t=<segundos>` se existir).
  - Detecta `formato='vertical'` quando path iniciar com `/shorts/`.
- **Instagram:** extrai tipo (`reel`, `reels`, `p`) e shortcode.
  - Remove todos os query params de tracking (`igsh`, `utm_*`, etc.).
  - Forma canônica: `https://www.instagram.com/reel/<CODE>/` ou `https://www.instagram.com/p/<CODE>/`.
  - Detecta `formato='vertical'` quando for `reel` ou `reels`.
- **Unicidade:** a URL normalizada é comparada antes de salvar; duplicatas retornam `400` com mensagem clara (`"Este vídeo já está cadastrado."`).

### 2.3 Contratos de API (`/api/videos/`)
- `GET /api/videos/` — `AllowAny`.
  - Ordenação padrão: `-data_aparicao, -created_at`.
  - Filtros: `?plataforma=youtube|instagram`, `?papel=<texto>`, `?destaque=true`, `?limit=<N>` (opcional; Home solicita `?limit=4&priorizar_destaque=true`).
  - Sem paginação destrutiva (alinhado aos demais domínios do portal; chips de `papel` na página `/videos` são derivados da lista carregada, evitando chamada extra).
- `GET /api/videos/<slug>/` — `AllowAny`.
- `POST /api/videos/` — `IsAuthenticated`, `IsPortalAdmin`, `IsUnderUsageLimit`.
  - Se `plataforma == 'instagram'` e `imagem` não for enviada manualmente: tenta baixar a `og:image` uma única vez (timeout `5s`, validação SSRF). Se falhar, **salva normalmente sem capa** (`imagem=None`, `thumbnail_url=None`) e inclui `aviso_capa` na resposta HTTP `201`.
- `PUT / PATCH /api/videos/<slug>/` — `IsAuthenticated`, `IsPortalAdmin`, `IsUnderUsageLimit`.
  - Semântica de `imagem`:
    - campo omitido → **mantém** a imagem existente;
    - novo arquivo enviado → **substitui** e agenda remoção do arquivo antigo via `transaction.on_commit(...)`;
    - flag `remover_imagem: true` → **apaga** o arquivo (via `transaction.on_commit(...)`) e zera `imagem=None`.
- `DELETE /api/videos/<slug>/` — `IsAuthenticated`, `IsPortalAdmin`, `IsUnderUsageLimit`.
  - Captura o nome do arquivo antes do delete e remove do storage somente dentro de `transaction.on_commit(...)`.
- `POST /api/videos/preview-metadata/` — `IsAuthenticated`, `IsPortalAdmin`, `throttle_classes` (ex.: `15/min`).
  - Request: `{ "url": "https://..." }`
  - Response **200 OK** (sempre que a URL for válida, mesmo com bloqueio do Instagram — sem HTTP 500):
    ```json
    {
      "url_normalizada": "https://www.youtube.com/watch?v=...",
      "plataforma": "youtube | instagram",
      "formato": "horizontal | vertical",
      "titulo": "string | null",
      "thumbnail_url": "string | null",
      "canal_veiculo": "string | null",
      "capa_baixada_automaticamente": false,
      "aviso": "string | null"
    }
    ```
  - Response **400 Bad Request**: URL inválida, fora da allowlist, esquema não-HTTPS ou payload malformado.

### 2.4 Segurança SSRF (`backend/videos/metadata_extractor.py`)
1. **Allowlist com sufixo estrito:**
   - Páginas: `youtube.com`, `www.youtube.com`, `m.youtube.com`, `youtu.be`, `instagram.com`, `www.instagram.com`.
   - Download de capa: `i.ytimg.com`, `img.youtube.com`, ou hostname terminado estritamente em `.cdninstagram.com` / `.fbcdn.net` (com o ponto inicial — nunca `endswith("cdninstagram.com")`).
2. **Proteção contra DNS Rebinding (TOCTOU):** resolver DNS uma única vez, rejeitar se qualquer IP retornado for `is_private`, `is_loopback`, `is_link_local`, `is_multicast`, `is_reserved` ou `is_unspecified` (`0.0.0.0`, `::`), e **fixar (pin)** o IP validado na conexão TCP/TLS (via adapter/socket customizado ou `urllib3` pool com `assert_hostname` preservado).
3. **oEmbed seguro:** a URL enviada a `https://www.youtube.com/oembed` é reconstruída **exclusivamente** a partir do `VIDEO_ID` extraído (`https://www.youtube.com/watch?v=<ID>`), nunca interpolando a URL crua.
4. **Redirects:** `allow_redirects=False`; seguir no máximo 2 hops revalidando allowlist + IP pinning. Se Instagram redirecionar para `/accounts/login/` ou retornar título genérico (`"Instagram"` / vazio / logo genérico), tratar como **bloqueado** (`titulo=None`, `thumbnail_url=None`, `aviso="Instagram bloqueou a leitura automática. Preencha o título e envie uma capa manualmente."`).
5. **Limites:** `timeout=5s`, HTML ≤ `512 KB`, imagem ≤ `5 MB`, validação de imagem real via Pillow (JPEG/PNG/WebP).

---

## 3. Arquitetura Frontend — Angular 20 Standalone

### 3.1 Rotas
- **`frontend/src/app/app.routes.ts`:**
  - `/videos` → `Videos` (pública, lazy)
  - `/admin/videos` → `AdminVideoList` (`authGuard`, lazy)
  - `/videos/novo` → `VideoCreate` (`authGuard`, lazy)
  - `/videos/editar/:slug` → `VideoCreate` (`authGuard`, lazy)
- **`frontend/src/app/app.routes.server.ts`:**
  - Adicionar `admin/videos`, `videos/novo`, `videos/editar/:slug` em `RenderMode.Client`.
  - `/videos` segue a regra pública `**` (`RenderMode.Prerender`).

### 3.2 Serviço e Componentes
- `frontend/src/app/services/videos.service.ts`: CRUD alinhado a `ProjetosService` + `previewMetadata(url)` com cancelamento RxJS (`switchMap`) para evitar respostas fora de ordem se a usuária trocar o link rapidamente.
- **Home (`home.html` / `home.ts`):** nova seção **"Vídeos & Aparições"** (até 4 cards priorizando `destaque=true`, depois mais recentes) + CTA *"Ver todos os vídeos"*.
- **Página `/videos`:**
  - Chips de filtro combináveis por **Plataforma** (`Todos`, `YouTube`, `Instagram`) e **Papel** (dinâmicos a partir dos itens carregados), com `aria-pressed="true|false"`.
  - Botão *"Limpar filtros"* no estado parcial sem resultados.
- **Cards de Vídeo:**
  - Container de thumbnail uniforme **`aspect-video` (16:9)** com `object-cover object-top`, `loading="lazy"`, `decoding="async"`, `alt=""` (evita leitura dupla, pois o `<a>` já tem `aria-label` completo).
  - Fallback `(error)` no `<img>` (ou quando `capa_url === null`) exibe placeholder visual elegante (ícone de vídeo + cor da plataforma via tokens semânticos `var(--*)`).
  - Selo discreto de plataforma + ícone de play + badge `"Short"` / `"Reel"` (se `vertical`) + `papel` + `data_aparicao`.
  - Link externo seguro: `target="_blank" rel="noopener noreferrer"` + `aria-label="Assistir '<titulo>' no <Plataforma> (abre em nova aba)"`.
- **Admin (`/videos/novo` e `/videos/editar/:slug`):**
  - Campo URL + botão **"Buscar dados"** (com estado de loading e aviso amigável caso Instagram bloqueie).
  - `descricao` em **`textarea` simples** (texto plano).
  - **Preview em tempo real** do card idêntico à vitrine.
  - Upload manual de capa (WebP) ou opção de remover capa existente (`remover_imagem: true`).
  - Botão salvar desabilitado durante envio (evita double-submit).

### 3.3 Estados de UI, Acessibilidade & Motion
- **Estados obrigatórios:** Loading (skeleton), Empty state (com CTA), Error state (acionável com retry), Partial (filtro sem resultados + limpar filtros), Success (toast).
- **WCAG 2.2 AA/AAA + APCA:** tokens semânticos (`var(--*)`), hierarquia de headings (`h2`/`h3`), foco visível (`focus-visible`), alvos de toque ≥ `44px` em mobile.
- **Animação & Motion:** apenas propriedades compositor-only (`transform`, `opacity`), sem loops imperativos `requestAnimationFrame` (`deltaTime` não aplicável), e respeito obrigatório a `@media (prefers-reduced-motion: reduce)`.

---

## 4. Rollback e Contingência

- **Banco:** migração puramente aditiva (`videos_video`). Rollback completo: `python manage.py migrate videos zero` (com backup prévio se houver dados cadastrados).
- **Storage:** arquivos em `media/videos/` são isolados e limpos sem afetar `blog/`, `artigos/`, `projetos/` ou `materiais/`.
- **Frontend:** feature desacoplada na rota `/videos` e seção independente na Home; remover o bloco na Home desativa a vitrine imediatamente.

---

## 5. Estratégia de Testes (Pirâmide AAA)

- **Backend (`backend/videos/tests.py`):**
  - **Unit:** normalização de URLs (YouTube `watch`, `youtu.be`, `shorts`, preservação de `?t=`, remoção de tracking; Instagram `reel`/`p`), bloqueio SSRF (HTTP, IP privado, `0.0.0.0`, `169.254.169.254`, domínio `evil-cdninstagram.com`, redirect para `/accounts/login/`, DNS rebinding).
  - **Integration:** CRUD `/api/videos/` (leitura pública, escrita restrita a admin, unicidade de `url_video`, filtros `plataforma`/`papel`/`destaque`, `remover_imagem` + `transaction.on_commit`), `preview-metadata` com mocks (sucesso YT, bloqueio IG retornando `200` + `aviso`, timeout `5s`, throttle) e salvamento IG sem capa quando download falha.
- **Frontend:**
  - Specs unitários para `VideoService`, filtros combináveis com `aria-pressed` em `Videos`, e preview/fallback/upload em `VideoCreate`.
  - Verificação de build SSG (`npm run build`).
