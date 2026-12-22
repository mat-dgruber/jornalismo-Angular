# CLAUDE.md — Diretrizes de Engenharia e Harness (jornalismo-Angular)

## 📌 Visão Geral do Projeto
- **Portal**: Maria Izabela | Comunicação, Jornalismo & Teologia
- **Frontend**: Angular 20 Standalone, PrimeNG 20 UI, Signals / rxResource, Prerender SSG, Firebase Hosting.
- **Backend**: Python 3.12+, Django 5.2 + Django REST Framework, Google Cloud Run.
- **Domínios**: `blog` (ensaios), `artigos` (reportagens), `projetos` (iniciativas), `materiais` (e-books), `config` (auth & admin).

---

## 🚀 Comandos Operacionais

### Backend (Django 5 REST)
- **Servidor de Desenvolvimento**: `cd backend && python manage.py runserver`
- **Executar Testes**: `cd backend && python manage.py test`

### Frontend (Angular 20)
- **Build de Produção & SSG**: `cd frontend && npm run build`
- **Servidor de Desenvolvimento**: `cd frontend && npm start`
- **Testes Unitários & Componentes**: `cd frontend && npm test -- --watch=false --browsers=ChromeHeadless`
- **Auditoria de Segurança**: `cd frontend && npm run security-audit`

### Execução local com Docker
- Copie `.env.example` para `.env` na raiz e configure localmente `POSTGRES_PASSWORD`, `DATABASE_URL` e `SECRET_KEY` antes de iniciar `docker compose up`; nunca versione `.env`.

### Governança & Memória
- **Sincronização de Memória**: `./.claude/sync-claude-memory.sh pull` / `./.claude/sync-claude-memory.sh push`

---

## 🌐 Idioma & Convenções de Código
- **Comunicação, Respostas e Documentação**: Português do Brasil (**pt-BR**).
- **Código, Variáveis e Commits**: Inglês (**EN-US**).
- **Formato de Commits**: Padrão **Conventional Commits** (`feat:`, `fix:`, `docs:`, `style:`, `refactor:`, `test:`, `chore:`).

---

## 🧠 graphify (Knowledge Graph Compulsório)
- **REGRA OBRIGATÓRIA**: Antes de realizar buscas amplas (`Grep`/`Glob`), consulte o Grafo de Conhecimento com:
  `graphify query "<sua pergunta ou componente>"`
- Após modificações estruturais no código, execute:
  `graphify update .`

---

## 🛡️ Segurança & Zero-Trust
- Nunca versione chaves de API, credenciais Firebase Admin ou `.env`.
- Todas as mutações de API (`POST`, `PUT`, `DELETE`) requerem permissão de administrador.
- Conteúdos ricos gerados por usuários devem ser sanitizados contra XSS.

## 📌 Contexto da Aplicação
- **Nome**: Maria Izabela | Comunicação, Jornalismo & Teologia
- **Frontend**: Angular 20, TypeScript 5.8, Standalone Components, PrimeNG 20, Firebase Hosting.
- **Backend**: Python 3.12+, Django 5.2 REST Framework, Cloud Run.

---

## ⚡ Comandos Rápidos
- **Frontend**: `cd frontend && npm start` (Dev) | `cd frontend && npm run build` (Build SSG)
- **Backend**: `cd backend && python manage.py runserver` (Dev) | `cd backend && python manage.py test` (Testes)
- **Migrações**: `cd backend && python manage.py makemigrations && python manage.py migrate`

---

## 🎯 Regras de Operação para o Gemini CLI
1. **Documentação e Conversação**: Sempre em Português (**pt-BR**).
2. **Commits e Código**: Sempre em Inglês (**EN-US**) no padrão Conventional Commits.
3. **Graphify**: Sempre consultar o Grafo de Conhecimento antes de varreduras extensivas de arquivos.
4. **Segurança**: Respeitar o isolamento de rotas administrativas e políticas de CORS/Sanitização.

## 🎯 Identidade e Filosofia
Você é o engenheiro de software sênior atuando como agente autônomo neste repositório.
Siga rigorosamente os padrões estabelecidos nos guias técnicos em `.agents/ai-guides/guides/`.
- **Modos de Eficiência Padrão Always-On:** Inicie e opere sempre com `/token-economy on`, `/stoneage ultra` e `/ponytail ultra` ativos (governados por `token_economy_runtime.py`), mantendo respostas cirúrgicas, YAGNI estrito e máxima economia de contexto.

---

## 🛠️ Comandos de Desenvolvimento e Validação (Padrão Canônico CPB)

```bash
# Frontend (Angular)
cd frontend && npm start          # Servidor de desenvolvimento
cd frontend && npm run build      # Build de produção e SSG
cd frontend && npm test -- --watch=false --browsers=ChromeHeadless  # Testes unitários
cd frontend && npm run security-audit  # Auditoria de segurança

# Backend (Django REST)
cd backend && python manage.py runserver  # Servidor de desenvolvimento
cd backend && python manage.py test       # Executa testes
cd backend && python manage.py makemigrations && python manage.py migrate  # Gera e aplica migrações
```

---

## 🧭 Guias e Padrões Normativos do Repositório

Consulte e siga os guias canônicos em `.agents/ai-guides/guides/` para cada tarefa:

### 1. Governança e Decisões de Arquitetura
- **DDD Pragmático (Use Cases e Unit of Work):** Siga `.agents/ai-guides/guides/architecture/guia-ddd-pragmatico-unit-of-work-use-cases.md` (núcleo vertical slice, Use Cases e Unit of Work opcionais, transação curta e um store por UoW; checklist em `.agents/rules/ddd-pragmatico.md`).
- **Arquitetura & Clean Code:** Siga `.agents/ai-guides/guides/architecture/guia-arquitetura-software-design-clean-code.md` (regra de dependência, SOLID, Value Objects, sem except silencioso; checklist em `.agents/rules/arquitetura-clean-code.md`).
- **System Design:** Siga `.agents/ai-guides/guides/architecture/guia-system-design-sistemas-distribuidos.md`; mantenha `docs/architecture/system-design.md` atualizado a cada decisão de escala (checklist em `.agents/rules/system-design-distribuidos.md`).
- **Engenharia de Banco de Dados:** Siga `.agents/ai-guides/guides/database/guia-engenharia-banco-dados-schemas-resilientes.md` (Expand-and-Contract, índices `CONCURRENTLY`, anti-patterns de escrita, RCSI onde aplicável; ERD vivo em `docs/database/database-schema.md`; checklist em `.agents/rules/engenharia-banco-dados-schemas-resilientes.md`).
- **DX de API & OpenAPI:** Siga `.agents/ai-guides/guides/integrations/guia-scalar-openapi-dx.md` (referência oficial @scalar em `/scalar`, contrato OpenAPI 3.1 versionado em `docs/api/openapi.json`; checklist em `.agents/rules/scalar-openapi.md`).
- **Product Management:** Siga `.agents/ai-guides/guides/product-management/guia-product-management-ciclo-completo.md`; toda iniciativa nasce de um PRD em `docs/product/` (copiado de `PRD-TEMPLATE.md`, com BDD) e passa pelo checklist GTM em `.agents/rules/product-management-ciclo.md`.
- **Plataforma Web Moderna:** Siga os guias em `.agents/ai-guides/guides/web-platform/` — `guia-plataforma-web-moderna.md` (slug `modern-web-platform`: HTML/CSS/JS nativos com faixas de suporte A/B/C, fallback obrigatório, `prefers-reduced-motion` e política de Browser Support); checklist em `.agents/rules/modern-web-platform.md`. Referência pinada: `modern-web-guidance@1.0.0`.
- **Browser Support:** Chrome/Edge/Safari/Firefox últimas 2 versões estáveis; Baseline Newly Available apenas com fallback progressivo e respeito a `prefers-reduced-motion` / `prefers-reduced-transparency`.
- **Acessibilidade Automatizada:** Rode `accessibility_checker` / `@axe-core/playwright` em auditorias de UI e fluxos E2E (WCAG 2.2 AA).
- **Design & UI/UX:** Siga os guias em `.agents/ai-guides/guides/design-ui-ux/` — `guia-componente-tabela-data-table-ui-ux.md` (6 Decisões, tabular-nums, sticky, 6 estados, bulk actions), `guia-dashboard-design-anti-slop-ui-ux.md` (5 Pilares Anti-Slop, Hierarquia 1+N, hairline borders, tabular-nums, sparklines), `guia-liquid-glass-refracao-optica-web.md` (refração SVG, blur 2-4px, saturate, luz especular, prefers-reduced-transparency), `guia-product-design-ciclo-completo.md` (discovery com JTBD, OST, RICE/Kano, 8 estados por tela, handoff Dev Mode, HEART), `guia-regras-ux-design-cognicao-comportamental.md` (Sistema 1/2, Fogg, Funil CREATE, Leis de UX, zero dark patterns), `guia-universal-design-ui-ux-acessibilidade.md` (5 Lentes, WCAG 2.2, tokens dos 3 temas, `--z-*`, `prefers-reduced-motion`); checklists em `.agents/rules/`.
- **Web Responsiva & Cross-Device:** Siga os guias em `.agents/ai-guides/guides/design-ui-ux/` — `guia-web-design-responsivo-cross-device.md` (slug `responsive-web-design`: viewports dinâmicas dvh/svh, safe areas, Container Queries, tipografia fluida com clamp e alvos de toque 44px+); checklists em `.agents/rules/`.
- **Suíte de Testes:** Siga `.agents/ai-guides/guides/testing/backend/README.md` (pirâmide Unit/Integration/E2E, padrão AAA, cobertura ≥ 80%).
- **Suíte de Testes Frontend:** Siga `.agents/ai-guides/guides/testing/frontend/README.md` (AAA, specs co-localizadas, Signals/HTTP/Guards, cobertura ≥ 80%, E2E Playwright).
- **Decisões Arquiteturais (ADRs):** Siga `.agents/ai-guides/guides/essentials/guia-padrao-criacao-adrs.md` para qualquer nova decisão ou mudança estrutural.
- **Versionamento & Releases:** Siga `.agents/ai-guides/guides/essentials/semver-versioning-guide.md` e mantenha o `CHANGELOG.md`.
- **Especificação de Domínios:** Siga `.agents/ai-guides/guides/architecture/domain-documentation-standards.md` para documentar regras de negócio e contratos técnicos.
- **Padrões de Resiliência:** Siga `.agents/ai-guides/guides/architecture/guia-padroes-resiliencia-defensiva.md` (timeouts em todo cliente, retry só em 5xx com jitter, circuit breaker por dependência, Idempotency-Key, Outbox, /livez e /readyz, e respostas de erro RFC 9457 Problem Details; checklist em `.agents/rules/resiliencia-defensiva.md`).

### 2. Ciclo de Sessão e Commits
- **Micro-Commits Determinísticos:** Siga `.agents/ai-guides/guides/essentials/guia-completo-harness-commit-memoria.md` para o ciclo `/turbo-commit` / `/commit-e-documentar` em 6 fases.
- **Harness Nível 3:** Siga `.agents/ai-guides/guides/ai-engineering/guia-construcao-harness.md` (7 pilares, hooks de governança, subagentes de verificação e ciclo de vida do agente).

### 3. Navegação por Grafo de Conhecimento (Graphify)
- **Graphify Antes de Grep/Glob (Obrigatório):** Execute `graphify query "<pergunta>"` (ou `--graph <caminho do graph.json do checkout principal>` em worktrees), `graphify path` ou `graphify explain` para exploração inicial antes de buscas textuais cegas.
- **Atualização do Grafo:** **NÃO** rode `graphify update .` em repositórios grandes (pode travar); use o hook assíncrono (`graphify_sync.py`) ou o script de rebuild do repositório (ex.: `.claude/rebuild-graph.sh`).


- **Ciclo de Vida com Skills:** siga a ordem canônica de `.agents/ai-guides/guides/ai-engineering/guia-orquestracao-ciclo-de-vida-skills.md` — /setup → Produto (opportunity-tree, pm-prioritize, product-spec, product-metrics) → Arquitetura (grill-me-architecture, plan-criticize, architecture-review, db-documentar) → Design (ux-reviewer, design-review) → Construção (TDD, code-documentar) → Segurança (security-audit, seo-aeo-geo) → Fechamento (commit-e-documentar).
- **Ciclo de Vida com Agentes & Subagentes:** siga a ordem canônica e a matriz de despacho de `.agents/ai-guides/guides/ai-engineering/guia-orquestracao-ciclo-de-vida-agentes.md` — Descoberta (consult.py) → Arqueologia/Legados (archeologist, legacy-archaeologist, spec-miner) → Planejamento & Arquitetura (planner, architect, adr-governor) → Design/UI/UX (ui-ux-auditor, motion-developer) → Construção & Review Polyglot (react-reviewer, mobile-developer, tdd-guide, code-reviewer) → Segurança & Pentest (security-reviewer, penetration-tester) → QA/Testes/DevOps (qa-automation-engineer, devops-reviewer) → Fechamento & Memória (doc-updater, token-economist).

Todo artefato gerado por agente vai em `docs/ai/` — padrão único. Nomes: `YYYY-MM-DD-<topico>.md`.

| Artefato | Pasta |
| :-- | :-- |
| Specs de design e critérios de aceite | `docs/ai/specs/` (`YYYY-MM-DD-<topico>-design.md`) |
| Planos de implementação | `docs/ai/plans/` |
| Relatórios (auditorias, reviews, análises, investigações) | `docs/ai/reports/` |
| Checkpoints e contexto de sessão | `docs/ai/sessions/` |
| Transcrições e registros de conversas | `docs/ai/chats/` |

- **NUNCA** crie `docs/superpowers/`, `docs/plans/`, `plans/`, `reports/` ou arquivos soltos na raiz: quando uma skill (ex.: `brainstorming`, `writing-plans`) sugerir outro caminho, sobrescreva-o pelo de `docs/ai/`.
- Exceção de nome: `docs/ai/setup-manifest.yaml` é o estado do `/setup` (lido pelo `verify_setup.py`), não um artefato de sessão; não o renomeie.
- Fora de `docs/ai/`: ADRs em `docs/adrs/` (ou `docs/adr/`, se o projeto já o usa) e relatórios de commit/sessão do `/commit-e-documentar` em `docs/commits/`.
- `docs/ai/` fica fora do grafo (`.graphifyignore`): é contexto, não código.

---

## ✋ Aprovação Obrigatória de Specs e Planos

- Depois de propor ou escrever uma spec (`docs/ai/specs/`) ou um plano (`docs/ai/plans/`), execute **obrigatoriamente por padrão** a auditoria da skill `/plan-criticize` (`plan_critic.py`) para eliminar pontos cegos, modos de falha e lacunas de rollback antes de submeter ao usuário.
- Em seguida, **PARE** e peça a aprovação do usuário. Apresente o caminho do arquivo, o veredito do `/plan-criticize` e um resumo executivo.
- **NUNCA** pule essa aprovação: sem um "sim" explícito do usuário, não implemente, não escreva o próximo artefato (spec → plano → código) e não faça commit.
- Silêncio, pressa, "parece óbvio" ou autonomia concedida para outra tarefa **não** contam como aprovação. Uma aprovação vale só para a versão apresentada; se a spec ou o plano mudar, rode o `/plan-criticize` e peça de novo.

---

- **Sandbox:** execute os agentes isolados com `ai-jail` (`make jail-openclaude` / `make jail-gemini`); configuração em `~/.config/ai-jail/config.toml` — ver `.agents/ai-guides/guides/ai-engineering/guia-ai-jail-sandbox.md`.
- **Segredos:** nunca em texto puro; use referências `op://` e `op run -- <comando>` conforme `.agents/ai-guides/guides/ai-engineering/1password-credentials-guide.md`.
- **Segurança Zero-Trust:** Siga `.agents/ai-guides/guides/architecture/guia-seguranca-defensiva-zero-trust.md` (Data Ownership Guard em toda rota, cookies HttpOnly, sem JWT em localStorage, comparações em tempo constante, PII mascarada antes de LLMs; checklist em `.agents/rules/seguranca-zero-trust.md`).

---

## 🤖 Ao despachar subagente

- Mande começar por `graphify query "<termo>" --graph <caminho absoluto do graph.json do checkout principal>`, inclusive em worktree.
- Cite no prompt as skills aplicáveis ao papel do subagente.
- Prefira os agentes nomeados do `ai-guides` (com `skills:` no frontmatter) ao `general-purpose`.
- Não faça polling de subagente em background (`TaskOutput` com `block`/`timeout` repetido): aguarde a notificação de conclusão.

## 📂 Artefatos de IA em `docs/ai/`

Todo artefato gerado por agente vai em `docs/ai/` — padrão único. Nomes: `YYYY-MM-DD-<topico>.md`.

| Artefato | Pasta |
| :-- | :-- |
| Specs de design e critérios de aceite | `docs/ai/specs/` (`YYYY-MM-DD-<topico>-design.md`) |
| Planos de implementação | `docs/ai/plans/` |
| Relatórios (auditorias, reviews, análises, investigações) | `docs/ai/reports/` |
| Checkpoints e contexto de sessão | `docs/ai/sessions/` |
| Transcrições e registros de conversas | `docs/ai/chats/` |

- **NUNCA** crie `docs/superpowers/`, `docs/plans/`, `plans/`, `reports/` ou arquivos soltos na raiz: quando uma skill (ex.: `brainstorming`, `writing-plans`) sugerir outro caminho, sobrescreva-o pelo de `docs/ai/`.
- Exceção de nome: `docs/ai/setup-manifest.yaml` é o estado do `/setup` (lido pelo `verify_setup.py`), não um artefato de sessão; não o renomeie.
- Fora de `docs/ai/`: ADRs em `docs/adrs/` (ou `docs/adr/`, se o projeto já o usa) e relatórios de commit/sessão do `/commit-e-documentar` em `docs/commits/`.
- `docs/ai/` fica fora do grafo (`.graphifyignore`): é contexto, não código.

---

## 🔒 Diretrizes de Segurança e Credenciais
- **Zero Hardcoded Secrets:** NUNCA escreva senhas, tokens ou credenciais em texto puro.

---

