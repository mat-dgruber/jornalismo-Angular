# System Design: Portal Maria Izabela — Comunicação, Jornalismo & Teologia

<!-- Fonte canônica: templates/architecture/system-design.md (guia-system-design-sistemas-distribuidos.md §1, The 4-Step Blueprint) — instalado por SYSD-02 -->

> Documento vivo. Seções 1 e 2 são preenchidas no setup; as demais evoluem com ADRs em `docs/adrs/`.
> Estimativas da seção 2 são ordens de grandeza baseadas no estado atual do projeto (portal editorial em produção, tráfego de nicho) e devem ser revisadas quando houver métricas reais (analytics/APM).

## 1. Escopo e Requisitos

### 1.1. Requisitos Funcionais Essenciais
- Publicar e ler conteúdo editorial em quatro domínios: blog (ensaios), artigos (reportagens), projetos (iniciativas) e materiais (e-books).
- Autenticação administrativa (Firebase) e autorização: toda mutação de API exige permissão de administrador.
- Painel administrativo de gestão de conteúdo e estatísticas de uso (`/api/admin/usage/`).
- Distribuição estática do frontend Angular com prerender SSG e descoberta por mecanismos (SEO, `llms.txt`, JSON-LD).
- Download de materiais e servindo de mídia (uploads administrativos).
- Sonda de liveness (`/livez`) independente de dependências externas.

### 1.2. Fora do Escopo (explicitamente descartado)
- Comentários de leitores, redes sociais, fóruns ou interação UGC.
- Paginação/assinatura paga, paywall ou e-commerce.
- Aplicativo mobile nativo e offline-first (guias mobile/desktop mantidos fora do setup).
- Multi-tenant, i18n de conteúdo e busca vetorial/RAG (sem demanda declarada).

### 1.3. Requisitos Não-Funcionais (QARs)
| Atributo | Meta | Como medir |
| :--- | :--- | :--- |
| Disponibilidade | 99,5% mensal (portal editorial de nicho) | HEALTHCHECK do Cloud Run + probe `/livez` |
| Latência | p99 < 500 ms para leitura de páginas SSG; p99 < 800 ms para API Django | APM/Cloud Run request latency |
| Consistência | CP para escritas administrativas (relacional OLTP transacional via `transaction.atomic`); AP/eventual para leitura de conteúdo publicado e recursos estáticos | Testes de contrato + reconciliação por cache/CDN |
| Durabilidade | RPO ≤ 1 dia (backup diário do Cloud SQL/Postgres); mídia em bucket GCS com versionamento | Backup agendado e restore testado |

## 2. Estimativas de Ordem de Grandeza (Back-of-the-Envelope)
| Métrica | Estimativa (hoje) | Estimativa (5 anos) | Base de cálculo |
| :--- | :--- | :--- | :--- |
| Usuários ativos diários (DAU) | ~300 | ~3 000 | Portal de nicho em produção; crescimento com SEO/AEO |
| QPS de leitura / escrita | 0,01 / 0,001 (pico ~0,1) | 0,1 / 0,01 (pico ~1) | [DAU × ações / 86 400 s; pico = 2-3×] |
| Storage total | < 5 GB | ~50 GB | [registros × tamanho médio: centenas de posts + mídia] |
| Largura de banda | < 100 MB/dia | ~1 GB/dia | [QPS × payload médio, dominado por assets SSG/CDN] |
| Cache (RAM) | 1 worker Gunicorn com 8 threads é suficiente | 2-4 workers/instâncias | [Pareto 80/20 do tráfego diário: leitura estática] |

## 3. Arquitetura de Alto Nível (High-Level Design)
[Diagrama C4 nível 1-2 (Mermaid) com fronteiras Frontend / Client Edge · Ingress / BFF · Backend Core · Persistência · Mensageria.]

## 4. Deep Dive e Gargalos
### 4.1. Consistência de Dados (CAP / PACELC)
[Decisão CP ou AP; quóruns N/R/W quando aplicável (W + R > N em caminhos críticos).]
### 4.2. Camada de Borda e Roteamento
[DNS/Anycast, CDN e cache-busting, LB L4/L7 com health checks, terminação TLS.]
### 4.3. Persistência e Sharding
[Paradigma (SQL/NoSQL/NewSQL), replicação, shard key e mitigação de hot partitions.]
### 4.4. Caching
[Topologia, estratégia de escrita, evicção e mitigação de stampede/avalanche/penetration.]
### 4.5. Assincronismo e Mensageria
[Filas vs. logs de eventos, semântica de entrega, idempotência, Outbox, DLQ com alertas, backpressure.]
### 4.6. Observabilidade
[Logs estruturados, métricas RED/USE e tracing OpenTelemetry.]

## 5. Decisões Registradas
| ADR | Decisão |
| :--- | :--- |
| [docs/adrs/0001-ddd-pragmatico.md] | DDD pragmático por módulos verticais com Use Cases e UoW transacional curto |
