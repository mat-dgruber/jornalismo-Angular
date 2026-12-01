# Spec de Design e Migração: Redesign Editorial ("Maria Izabela")

**Data:** 2026-11-29  
**Escopo:** Redesign do Portal Angular 20 (`frontend/`) em worktree separada (`worktree/redesign-editorial`), seguindo o protótipo editorial de referência (Notches / Cantos Invertidos, tipografia *Cormorant Garamond* + *Plus Jakarta Sans*, paleta *Paper / Lilac / Plum*) com blindagem de acessibilidade (WCAG 2.2 AA/AAA + APCA), responsividade moderna (`dvh`, `clamp()`, `@container`), motion seguro (`prefers-reduced-motion`) e preservação integral dos serviços/rotas/SSR existentes.

---

## 1. Contexto e Objetivo

Substituir a estética atual (*Modern Archivist* com `#fff7fc` / `Newsreader` / `Manrope`) pela nova direção **Editorial Autoral com Cantos Invertidos (Notches)**, mantendo:
- **Zero regressão funcional:** Integração real com `ArtigosService`, `MateriaisService`, `ProjetosService`, `BlogService`, `Contato`, modal de Certificações/Lattes (`isCertificationsModalVisible`), rotas públicas e área administrativa (`/admin/*`).
- **SSR & Prerender Static (`@angular/ssr`):** Toda manipulação de DOM (`IntersectionObserver`, `navigator.clipboard`, `matchMedia`) protegida por `isPlatformBrowser(this.platformId)`.
- **Isolamento em Worktree:** Desenvolvimento e testes em uma git worktree dedicada para validação antes de qualquer merge em `main`.

---

## 2. Matriz Comparativa de Direções de Design (`/design` Fan-Out)

| Perspectiva | Filosofia Estética | Trade-off Principal | Decisão para o Portal |
| :--- | :--- | :--- | :--- |
| **Autoral / Editorial (`huashu-design`)** | Assimetria 60/40, *Notches* invertidos, serifada clássica (*Cormorant Garamond*), seção escura `#1D1620` | Exige precisão de subpixel (`0.5px`) nos cantos invertidos | **Adotada (Principal)** — Alinha 100% com o HTML de referência e identidade jornalística/teológica |
| **Bento Grid Moderno (`frontend-design`)** | Cards táteis modulares, Vitrine de Materiais 3-col, Bento de Projetos 12+6+6 | Depende de grid balanceado em viewports médias | **Adotada (Estrutura)** — Base estrutural das seções Materiais, Projetos e Contato |
| **Minimalista (`impeccable`)** | Contenção visual, espaço negativo, *hairline borders* (`1px`) | Pode parecer austero se sem contraste cromático | **Combinada** — Aplicada nos 3 pilares do "Sobre Mim" e lista limpa de artigos |
| **Ergonomia Tátil (`mobile-design` / `responsive-web-design`)** | Alvos `>= 44px`, `dvh`, `safe-area-inset`, `@container`, `clamp()` | Ajusta padding das pílulas do protótipo original | **Obrigatória** — Corrige alvos < 44px do HTML de referência em dispositivos touch |
| **Governança de Tokens (`grill-me-design-system`)** | Tokens semânticos 3-tier, contraste WCAG 2.2 + APCA, interop PrimeNG | Overhead inicial de refatoração em `styles.css` e `app.config.ts` | **Obrigatória** — Garante consistência entre páginas públicas, PrimeNG e `/admin` |

---

## 3. Matriz Comparativa de Motion (`/animacao` Fan-Out)

| Perspectiva | Impacto Visual | Impacto no Bundle | Carga CPU/GPU | Decisão |
| :--- | :--- | :--- | :--- | :--- |
| **Micro-interações CSS (`motion-design`)** | Sutil / Editorial fluido (`cubic-bezier(0.22, 1, 0.36, 1)`) | **0 KB** | Baixíssima (Compositor: `transform`, `opacity`) | **Adotada** — Scroll reveal via `IntersectionObserver`, hover em cards (`@media (hover: hover)`) e transições de modal/toast |
| **Creative Coding (`genjutsu/cast`)** | Alto / Expressivo | ~5-15 KB | Média | Descartada (overengineering para portal editorial) |
| **Timelines & Scroll (`gsap-*`)** | Coreografado | ~25-60 KB | Média-Baixa | Descartada (reduz performance LCP/SSG sem ganho real) |
| **3D & Shaders (`threejs-*`)** | Máximo / Imersivo | ~150-500 KB | Alta | Descartada |

**Invariantes de Motion:**
- Apenas propriedades compositor-only (`transform`, `opacity`).
- `@media (prefers-reduced-motion: reduce)` desativa transições/revelações e exibe conteúdo imediatamente (`opacity: 1; transform: none`).

---

## 4. Auditoria Prévia do Código de Referência (`/design-review` & `/design-system-migration`)

Problemas identificados no protótipo HTML/Tailwind de referência que serão **corrigidos** na migração para Angular 20:

1. **Stack CSS (Tailwind CDN vs CSS Canônico):** O projeto Angular não usa Tailwind (usa CSS puro + PrimeNG 20). Adicionar Tailwind CDN violaria performance/SSR/CSP. **Solução:** Implementar tokens semânticos (`--bg-paper`, `--lilac-soft`, `--plum`, `--plum-deep`, `--ink`, `--ink-muted`) e classes utilitárias/estruturais em CSS nativo moderno (`styles.css` + CSS por componente), mantendo `anyComponentStyle` dentro do budget (`4kB` warning / `8kB` error).
2. **Alvos de Toque (`< 44px`):** Pílulas de navegação (`py-1.5`), filtros (`py-2`), botões de fechar (`40x40px`) estão abaixo de `44x44px`. **Solução:** Garantir `min-height: 44px` e `min-width: 44px` nos controles interativos (ou área clicável expandida) em viewports touch (`@media (pointer: coarse)` / padrão acessível).
3. **Semântica & Teclado:** O protótipo usa `<article onclick="...">`, que não é focável por teclado nem acessível a leitores de tela. **Solução:** Usar links (`<a [routerLink]="...">`) ou botões semânticos (`<button type="button">`) dentro dos cards, com `:focus-visible` usando `--focus-ring`.
4. **Hover em Dispositivos Touch:** `group-hover:scale-105` dispara estados presos no mobile. **Solução:** Envolver efeitos de hover em `@media (hover: hover)`.
5. **Viewport & Safe Areas:** `min-h-[...]` e modais/toasts sem `dvh` e `env(safe-area-inset-*)`. **Solução:** Atualizar `index.html` com `viewport-fit=cover`, usar `100dvh` com fallback `100vh` e `safe-area-inset-bottom` em elementos fixos.
6. **API de Clipboard Deprecada:** Protótipo usa `document.execCommand('copy')`. **Solução:** Usar `navigator.clipboard.writeText()` com fallback seguro e `aria-live="polite"` para feedback.
7. **Estados Completos de UI (Anti-CLS):** O protótipo tem apenas dados estáticos. **Solução:** Preservar estados `loading` (`p-skeleton` com dimensões equivalentes), `empty` (mensagem orientativa + CTA) e `error` (mensagem acionável com botão de retry) consumindo os serviços reais.

---

## 5. Arquitetura de Implementação e Arquivos Afetados

### Fase 0: Isolamento em Worktree
- Criar branch e worktree dedicada: `git worktree add .claude/worktrees/redesign-editorial -b feat/editorial-redesign`.
- Verificar build/testes iniciais na worktree (`cd frontend && npm run build` / `npm test -- --watch=false --browsers=ChromeHeadless`).

### Fase 1: Design Tokens, Tipografia & Sistema de Notches
- `frontend/src/index.html`: Atualizar `<meta name="viewport" ... viewport-fit=cover>`, carregar fontes `Cormorant Garamond` e `Plus Jakarta Sans` via `<link>`, atualizar `theme-color` para `#FAF7FA`.
- `frontend/src/styles.css`: Definir tokens 3-tier (`--bg-paper: #FAF7FA`, `--lilac-soft: #F3ECF4`, `--lilac-accent: #E9D5EC`, `--lilac-muted: #D9C2DD`, `--plum: #463144`, `--plum-hover: #352433`, `--plum-deep: #1D1620`, `--ink: #231922`, `--ink-muted: #625360`), escala tipográfica fluida `clamp()`, z-index scale (`--z-base`..`--z-toast`), sistema `.notch-*` (`top-center`, `top-right`, `bottom-left`, `bottom-right`, `.notch-dark`), `.reveal` com `prefers-reduced-motion`, layouts Bento compartilhados e `:focus-visible` (mantendo `home.css` `< 4kB`).
- `frontend/src/app/app.config.ts`: Atualizar `MyPreset` do PrimeNG (`@primeuix/themes/lara`) para a paleta Plum/Lilac/Paper, validando também a legibilidade nas rotas `/admin/*`.

### Fase 2: Shell Global (Header & Footer)
- `frontend/src/app/components/header/` (`header.html`, `header.css`, `header.ts`):
  - No Desktop (`>= 768px`) na Home: barra minimalista / notch central com monograma tipográfico `MI` (substituindo `Mabelaaaa-logo-transparente.webp` ou mantendo `aria-label="Maria Izabela — início"` para acessibilidade) + pílulas de navegação (`Artigos`, `Materiais`, `Projetos`, `Sobre`, `Contato`); nas páginas internas (`/artigos`, `/blog`, `/materiais`, `/projetos`, `/contato`), barra superior editorial limpa mantendo `isHomePage()` compatível com `header.spec.ts`.
  - No Mobile (`< 768px`): barra superior limpa com monograma `MI` + botão hambúrguer `>= 44x44px` + dropdown menu acessível (`aria-expanded`).
- `frontend/src/app/components/footer/` (`footer.html`, `footer.css`, `footer.ts`):
  - Rodapé editorial minimalista com monograma `MI`, links de navegação, copyright dinâmico (`currentYear`) e botão pílula "Voltar ao topo" (scroll protegido por `isPlatformBrowser`).

### Fase 3: Redesign da Home (`frontend/src/app/components/home/`)
Ajustar `slice` em `home.ts` para `slice(0, 4)` em `recentArticles`, `slice(0, 3)` em `recentMaterials` e `recentProjects`, e `slice(0, 2)` em `recentPosts` (preservando as asserções de `home.spec.ts`). Estruturar as seções seguindo o protótipo e conectando aos serviços reais:
1. **Hero Editorial:** Card arredondado (`28px`/`32px`), imagem de fundo local `assets/Imagens/hero-classic-neutral.webp` (já existente em `public/assets/Imagens/`) com scrim gradiente duplo, badge glassmorphism (`Jornalismo • Comunicação • Teologia`), `<h1>` *Maria Izabela* em *Cormorant Garamond*, subtítulo itálico, CTAs no notch inferior esquerdo (`Ver Conteúdos`, `Entre em Contato`), e mini-card *Último Artigo* no notch superior direito (derivado de `recentArticles[0]` com fallback para `latestArticle`, abrindo modal de prévia ou `link_externo`).
2. **Artigos Recentes (Grid Assimétrico 60/40 + Filtros):** Como `Artigo` não possui `category` nem `readTime`, os filtros usarão os `local_publicacao` únicos disponíveis (com pílula `"Todos"` padrão) ou combinarão com `Post` se aplicável, e `readTime` será calculado deterministicamente a partir da contagem de palavras de `conteudo` (mín. `1 min`). Artigo destaque à esquerda (notch `readTime ↗`) e lista limpa à direita, abrindo modal editorial de prévia (com link para `link_externo` quando houver), mantendo `loading` (`p-skeleton`), `empty` e `error` states.
3. **Materiais de Estudo (Vitrine Tátil 3 Colunas):** Cards `--lilac-soft` com mockup tátil de livreto (`.book-spine`), badge de `material.category`, descrição e notch inferior direito com botão `Baixar`/`Acessar` conectado a `MateriaisService` / `/materiais`.
4. **Projetos em Destaque (Seção Escura `#1D1620` `.notch-dark`):** Bento grid 12 + 6 + 6 colunas com `recentProjects[0]` (ou `featuredProject` TCC `/projeto-tcc`) em destaque horizontal e os demais cards em 6 colunas, notch inferior direito em `#1D1620`, navegando para `['/projetos', project.slug]` ou `/projeto-tcc`.
5. **Blog / Ensaios (Compatibilidade sem Regressão):** Manter seção condicional `@if (isLoadingPosts || recentPosts.length > 0)` integrada ao novo visual editorial (cards minimalistas `--lilac-soft`), garantindo zero regressão para `BlogService` e `home.spec.ts`.
6. **Sobre Mim (Retrato Editorial + Manifesto + 3 Pilares):** Grid 5/7 com retrato local `assets/Imagens/mariaizabela.webp` + notch inferior esquerdo (`Comunicação • Pesquisa • Escrita`), manifesto, 3 pilares com hairline border (`Jornalismo`, `Produção Editorial`, `Pesquisa Teológica`) e botão para abrir o modal existente de `Certificações & Formação (Lattes)` (`showCertifications()`).
7. **Contato (Bento Card `#F3ECF4`):** E-mail copiável (`contato@mariaizabela.com.br` com `navigator.clipboard` protegido por `isPlatformBrowser` + toast), pílulas de redes sociais (LinkedIn, Lattes) e formulário integrado ao endpoint Formspree (`https://formspree.io/f/mwpnpgrg`), mantendo o contrato `{ nome, email, mensagem }` (prefixando `[Assunto]` na mensagem ou enviando campo opcional sem quebrar `contato.spec.ts`).

### Fase 4: Consistência nas Subpáginas Públicas
- Aplicar os novos tokens e tipografia em `artigos`, `materiais`, `projetos`, `blog`, `post-detail`, `projeto-detail` e `contato` para que a navegação entre Home e rotas internas seja visualmente coesa.

---

## 6. Restrições Técnicas, Pre-Mortem & Modos de Falha

### Restrições Técnicas
- **Budgets Angular (`angular.json`):** `anyComponentStyle` limitado a `4kB` (warning) / `8kB` (error); bundle inicial <= `2MB`. Estilos compartilhados (tokens, `.notch-*`, `.reveal`) ficam em `styles.css`.
- **Zero Dependências Novas:** Não instalar Tailwind CSS nem bibliotecas JS de animação; CSS nativo + PrimeNG 20 (`@primeuix/themes`).
- **SSR/Prerender (`outputMode: "static"`):** Nenhum acesso direto a `window`, `document`, `IntersectionObserver` ou `navigator` fora de `isPlatformBrowser(this.platformId)`.
- **Governança `docs/ai/`:** Todos os artefatos de spec/plano/report permanecem em `docs/ai/` e este trabalho é isolado em worktree.

### Pre-Mortem & Blast Radius
1. **Quebra no Prerender SSG (`ng build`):** Se algum componente acessar `document` ou `IntersectionObserver` no `ngOnInit`/`ngAfterViewInit` sem `isPlatformBrowser`, o prerender falha. *Mitigação:* Guard obrigatório com `isPlatformBrowser` e validação com `npm run build`.
2. **Estouro de `anyComponentStyle` (> 4kB/8kB):** CSS de notches ou bento grid duplicado em `home.css` pode exceder o budget. *Mitigação:* Centralizar `.notch-*` e tokens em `styles.css`.
3. **Subpixel Ghost Lines nos Notches:** Em telas HiDPI/zoom, `radial-gradient` pode deixar linha de 1px. *Mitigação:* Compensação `0.5px` já prevista no CSS de referência e teste visual em 100%/125%/150%.
4. **Falha de API / Timeout no Carregamento da Home:** Se `ArtigosService`, `MateriaisService` ou `ProjetosService` falharem ou retornarem vazio, a Home não pode quebrar nem exibir spinners infinitos. *Mitigação:* Skeletons substituídos por *Empty State* orientativo ou *Error State* com retry.

---

## 7. Estratégia de Testes, Rollback e Verificação

1. **Testes Unitários:** Atualizar e rodar `cd frontend && npm test -- --watch=false --browsers=ChromeHeadless` (garantindo que `home.spec.ts`, `header.spec.ts`, `footer.spec.ts` e demais specs passem 100%).
2. **Typecheck & Build SSG:** Rodar `cd frontend && npm run typecheck` e `cd frontend && npm run build` (validando Prerender SSR sem erros de `window`/`document` e budgets de CSS).
3. **Auditoria de Segurança:** Rodar `cd frontend && npm run security-audit`.
4. **Rollback:** Como todo o trabalho ocorre em uma worktree separada (`.claude/worktrees/redesign-editorial`, branch `feat/editorial-redesign`), `main` permanece intacta. Rollback completo é imediato via `git worktree remove` e `git branch -D feat/editorial-redesign`.
