# Artigos & Reportagens — Visão Geral

## 1. Propósito e Contexto de Negócio
Gerencia a publicação e exibição editorial do módulo `artigos` no portal Maria Izabela.

## 2. Entidades Principais e Relacionamentos
- `Artigo` (`titulo`, `subtitulo`, `conteudo`, `data_publicacao`, `local_publicacao`, `link_externo`, `imagem`, `slug`)

## 3. Fluxo de Trabalho Geral
1. Visitante consulta listagem ou detalhe público via GET.
2. Administrador autenticado cria, edita ou remove registros no painel `/admin`.
