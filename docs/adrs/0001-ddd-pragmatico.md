<!--
================================================================================
LOG DE MANUTENÇÃO DE DOCUMENTAÇÃO
--------------------------------------------------------------------------------
Data       | Autor          | Descrição
--------------------------------------------------------------------------------
2026-11-29 | OpenClaude     | Criação da ADR 0001 detalhando adesão ao DDD pragmático.
================================================================================
-->

# ADR 0001: Adotar DDD pragmático por módulos verticais no backend Django

| Metadado | Detalhe |
| :--- | :--- |
| **Status** | **Aprovada** (2026-11-29) |
| **Decisores** | Matheus Diniz |
| **Tags** | `[architecture]`, `[backend]`, `[database]` |
| **Impacto Sistêmico** | Médio (backend Django: blog, artigos, projetos, materiais e config) |
| **ADRs Relacionadas** | N/A |

## Contexto
O backend Django é um sistema existente em produção, organizado em módulos de domínio (blog, artigos, projetos, materiais e config). O `/setup` declarou `backend_style: enxuto`, `backend_blocks: [use_cases, uow]` e `stores: [relacional, documentos]`. É preciso registrar a decisão de não adotar uma arquitetura Clean/Hexagonal purista, mantendo os módulos verticais e os modelos Django atuais, com fluxos de aplicação explícitos e limites transacionais curtos.

### Riscos Identificados e Problemas a Resolver:
1. **Orquestração implícita em views**: regras de negócio espalhadas em views/serializers dificultam testes e evolução; a solução precisa tornar os fluxos explícitos sem sobre-arquitetura.
2. **Transações amplas cruzando stores**: o banco relacional e o store documental não compartilham transação; ampliar o Unit of Work além de um store criaria falsa consistência.
3. **Custo de manutenção de camadas puristas**: impor ports/adapters puros a um monolito Django traria mais abstração do que benefício para o time atual.

---

## 1. Fundamentação Jurídica & Fontes Normativas Diretas (Se aplicável)

Não se aplica — a decisão é de arquitetura de software sem impacto jurídico/normativo direto.

---

## 2. Decisão de Arquitetura

Adotar DDD pragmático (`backend_style: enxuto`), com Use Cases em todos os módulos (`backend_blocks: [use_cases, uow]`) e Unit of Work para operações transacionais, implementado com `transaction.atomic` do Django. Preservar a organização por módulos verticais e os modelos híbridos do ORM; a adoção de Use Cases não exige camadas genéricas adicionais quando o fluxo pode permanecer simples, e o UoW é aplicado apenas onde há unidade de trabalho transacional.

## Escopo do Unit of Work

| Store | UoW cobre? | Por quê | Consistência entre stores |
| :--- | :--- | :--- | :--- |
| Relacional OLTP | Sim | `transaction.atomic` delimita uma transação curta para manter invariantes relacionais. | Escritas que também afetem documentos não compartilham transação; coordenar com Outbox/eventos idempotentes ou reconciliação. |
| Documentos | Não por padrão | O store documental não é recurso transacional compartilhado com o relacional; só adotar transação multi-documento se um invariante concreto exigir. | Consistência eventual por eventos, Outbox ou reconciliação idempotente; nunca ampliar o UoW relacional para dois stores. |

### Matriz de Avaliação de Alternativas (Trade-off Matrix)

| Critério de Avaliação | Opção A: Sem DDD (views anêmicas) | Opção B: DDD enxuto (Eleita) | Opção C: Clean/Hexagonal purista |
| :--- | :--- | :--- | :--- |
| **Custo / Esforço** | Baixo | Médio | Alto |
| **Latência / Performance** | Baixo impacto | Baixo impacto | Baixo impacto (mais camadas) |
| **Segurança & Privacidade** | Neutro | Neutro | Neutro |
| **Complexidade Operacional** | Baixa | Média | Alta |
| **Curva de Aprendizado** | Rápida | Moderada | Longa |

```text
Requisição HTTP
  -> View (thin)
    -> Use Case (módulo vertical: orquestração + regras)
      -> UoW (transaction.atomic — só em stores transacionais)
        -> Model/ORM (Postgres OLTP)  +  Store documental (eventual)
```

---

## 3. Matriz de Implementação Técnica (*IN-CODE*)

### 3.1 Camada de Backend / API Gateway
- **Use Cases**: um módulo de aplicação por fluxo (ex.: publicar artigo) em cada app Django; views delegam a ele.
- **Unit of Work**: helper de transação curta sobre `transaction.atomic`, cobrindo um único store por invocação.
- **Checklist**: `.agents/rules/ddd-pragmatico.md` orienta revisões de código.

### 3.2 Camada de Frontend / Client
- Sem mudança de contrato — o frontend Angular continua consumindo as mesmas rotas DRF.

### 3.3 Camada de Persistência e Banco de Dados (ANSI SQL)
- Sem DDL novo: o Unit of Work usa as tabelas existentes do Postgres; o store documental é acessado fora da transação relacional.

---

## 4. Matriz de Governança & Ações Institucionais (*OFF-CODE*) (Se aplicável)

Não se aplica.

---

## 5. Prazos Legais de Guarda e Políticas de Retenção (Se aplicável)

Não se aplica.

---

## 6. Matriz de Conformidade e Mitigação de Riscos

| Risco Mapeado no Contexto | Impacto Potencial | Mitigação Arquitetural e Técnica Adotada |
| :--- | :--- | :--- |
| Orquestração implícita em views | Médio | Use Cases explícitos por fluxo; checklist `.agents/rules/ddd-pragmatico.md`. |
| Transações cruzando stores | Alto | UoW restrito a um store; entre stores, Outbox/eventos idempotentes ou reconciliação. |
| Over-engineering purista | Médio | Estilo enxuto declarado no manifesto; evolução para purista só por ADR fundamentada. |

---

## 7. Consequências e Resultados

### Positivas
- **Fluxos explícitos**: regras de negócio centralizadas em Use Cases, testáveis sem HTTP.
- **Transações curtas e previsíveis**: `transaction.atomic` por store, com invariantes claras.

### Mitigações e Desafios Gerenciados
- **Mais arquivos e chamadas**: aceito; usar abstrações genéricas apenas quando o fluxo realmente exigir.
- **Consistência entre stores**: eventual por desenho; reconciliação idempotente quando houver escrita dupla.
