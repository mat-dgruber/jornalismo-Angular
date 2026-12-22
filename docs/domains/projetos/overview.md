# Projetos — Visão Geral

## 1. Propósito e Contexto de Negócio
Gerencia a publicação e exibição editorial do módulo `projetos` no portal Maria Izabela.

## 2. Entidades Principais e Relacionamentos
- `Projeto` (`titulo`, `subtitulo`, `descricao`, `conteudo`, `data_realizacao`, `tipo`, `link_externo`, `imagem`, `slug`)

## 3. Fluxo de Trabalho Geral
1. Visitante consulta listagem ou detalhe público via GET.
2. Administrador autenticado cria, edita ou remove registros no painel `/admin`.
