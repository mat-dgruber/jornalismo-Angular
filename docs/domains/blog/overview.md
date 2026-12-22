# Blog (Ensaios) — Visão Geral

## 1. Propósito e Contexto de Negócio
Gerencia a publicação e exibição editorial do módulo `blog` no portal Maria Izabela.

## 2. Entidades Principais e Relacionamentos
- `Post` (FK `author -> auth.User`, `title`, `subtitle`, `slug`, `content`, `category`, `image`, `published_date`)

## 3. Fluxo de Trabalho Geral
1. Visitante consulta listagem ou detalhe público via GET.
2. Administrador autenticado cria, edita ou remove registros no painel `/admin`.
