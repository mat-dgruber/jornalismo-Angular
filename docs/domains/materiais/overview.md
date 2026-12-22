# Materiais & E-books — Visão Geral

## 1. Propósito e Contexto de Negócio
Gerencia a publicação e exibição editorial do módulo `materiais` no portal Maria Izabela.

## 2. Entidades Principais e Relacionamentos
- `Material` (`name`, `description`, `file`, `image`, `category`, `slug`, `type`, `external_link`, `price`)

## 3. Fluxo de Trabalho Geral
1. Visitante consulta listagem ou detalhe público via GET.
2. Administrador autenticado cria, edita ou remove registros no painel `/admin`.
