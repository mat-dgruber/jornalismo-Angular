<!--
================================================================================
LOG DE MANUTENÇÃO DE DOCUMENTAÇÃO
--------------------------------------------------------------------------------
Data       | Autor          | Descrição
--------------------------------------------------------------------------------
2026-12-18 | Antigravity    | Criação da ADR 0003 (Lazy loading, Quill assets, CSP e 3 temas).
================================================================================
-->

# ADR 0003: Lazy loading Angular 20, Quill CSS via assets, CSP estático e 3 temas

| Metadado | Detalhe |
| :--- | :--- |
| **Status** | **Aprovada** (2026-12-18) |
| **Decisores** | Matheus Diniz |
| **Tags** | `[frontend]`, `[performance]`, `[accessibility]`, `[security]` |
| **Impacto Sistêmico** | Médio (bundle inicial, CSP no Firebase Hosting e WCAG 2.2) |
| **ADRs Relacionadas** | ADR 0002 |

## Contexto
Todas as 24 rotas eram carregadas eagerly com `quill.snow.css` no bundle global; `withEventReplay()` gerava script inline incompatível com CSP estrito em hosting estático; havia 17 `<main>` duplicados e apenas tema claro sem `prefers-reduced-transparency`.

## 2. Decisão de Arquitetura
1. Converter as 24 rotas de `app.routes.ts` para `loadComponent`.
2. Copiar `quill.snow.css` via `assets/quill/quill.snow.css` (imune a `outputHashing: "all"`) e carregá-lo sob demanda via `QuillStyleLoaderService` (guardado por `isPlatformBrowser`).
3. Remover `withEventReplay()` de `provideClientHydration()` para viabilizar CSP sem `'unsafe-inline'` em `script-src` no Firebase Hosting.
4. Garantir um único landmark `<main>` (`app.html`), 3 temas (`[data-theme="light|dark|high-contrast"]`), fallback `prefers-reduced-transparency`, Container Queries em `.admin-table-wrap` e alvos `44px` em `.admin-icon-btn`.

## Consequências
- **Positivas:** menor bundle inicial, zero violação de CSP por hidratação e conformidade WCAG 2.2.
- **Cuidados:** `style-src` mantém `'unsafe-inline'` devido aos estilos dinâmicos do PrimeNG/Quill em hosting estático.
