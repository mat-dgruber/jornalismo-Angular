# ==============================================================================
# Makefile Canônico - Padrão de Engenharia CPB (Backend Python / FastAPI / Docker / IA)
# ==============================================================================

SHELL := /bin/bash

# Configurações de Ambiente
ENV_FILE ?= backend/.env
ENV_EXAMPLE_FILE ?= .env.example
COMPOSE_CMD := docker compose $(if $(wildcard backend/.env),--env-file backend/.env,)

# Pacotes MCP globais para Agentes de IA
NODE_NPX_PACKAGES := \
	@modelcontextprotocol/server-sequential-thinking \
	@playwright/mcp@latest \
	@upstash/context7-mcp \
	@modelcontextprotocol/server-github \
	figma-mcp \
	discord-mcp-server \
	@_davideast/stitch-mcp

# ==============================================================================
# 1. COMANDOS PRINCIPAIS & HELP INTERATIVO
# ==============================================================================

.PHONY: help dev prod start start-prod stop stop-prod restart restart-prod \
        logs logs-prod status health clean clean-cache clean-all \
        lint typecheck openapi test test-e2e \
        setup setup-node setup-python install-browsers env check-env clean-env export-env \
        pull-memory push-memory jail-setup jail-openclaude jail-gemini \
        check-node check-python check-pip

# Default target
help: ## Exibir comandos disponíveis
	@printf "\n"
	@printf "  \033[1mBackend API\033[0m - Comandos disponíveis (Padrão Canônico CPB)\n"
	@printf "\n"
	@printf "  \033[1;33m🐳 Docker & Contêineres\033[0m\n"
	@printf "  \033[36m  dev\033[0m              Build e start do ambiente de desenvolvimento\n"
	@printf "  \033[36m  prod\033[0m             Build e start do ambiente de produção\n"
	@printf "  \033[36m  start\033[0m            Iniciar containers de desenvolvimento\n"
	@printf "  \033[36m  start-prod\033[0m       Iniciar containers de produção\n"
	@printf "  \033[36m  stop\033[0m             Parar containers de desenvolvimento\n"
	@printf "  \033[36m  stop-prod\033[0m        Parar containers de produção\n"
	@printf "  \033[36m  restart\033[0m          Reiniciar containers de desenvolvimento\n"
	@printf "  \033[36m  restart-prod\033[0m     Reiniciar containers de produção\n"
	@printf "  \033[36m  logs\033[0m             Ver logs de desenvolvimento\n"
	@printf "  \033[36m  logs-prod\033[0m        Ver logs de produção\n"
	@printf "  \033[36m  status\033[0m           Status de todos os containers\n"
	@printf "  \033[36m  health\033[0m           Verificar saúde da aplicação\n"
	@printf "  \033[36m  clean\033[0m            Limpar recursos Docker\n"
	@printf "  \033[36m  clean-cache\033[0m      Limpar cache de build Docker\n"
	@printf "  \033[36m  clean-all\033[0m        Limpar containers e volume do banco\n"
	@printf "\n"
	@printf "  \033[1;33m🧪 Testes e Qualidade (Zero-Turn)\033[0m\n"
	@printf "  \033[36m  lint\033[0m             Verificar código com Ruff e import-linter\n"
	@printf "  \033[36m  typecheck\033[0m        Verificar tipos do backend com ty\n"
	@printf "  \033[36m  openapi\033[0m          Exportar contrato OpenAPI 3.1\n"
	@printf "  \033[36m  test\033[0m             Executar testes backend (pytest) e frontend (Karma)\n"
	@printf "  \033[36m  test-e2e\033[0m         Executar testes End-to-End com Playwright\n"
	@printf "\n"
	@printf "  \033[1;33m🤖 Ambiente de IA / Harness / MCPs\033[0m\n"
	@printf "  \033[36m  setup\033[0m            Instalar dependências Node/Python, browsers e configurar .env\n"
	@printf "  \033[36m  setup-node\033[0m       Instalar pacotes npm globais necessários (MCPs)\n"
	@printf "  \033[36m  setup-python\033[0m     Instalar mempalace via pip\n"
	@printf "  \033[36m  install-browsers\033[0m Instalar browsers do Playwright\n"
	@printf "  \033[36m  env\033[0m              Criar arquivo .env baseado no .env.example\n"
	@printf "  \033[36m  check-env\033[0m        Verificar se o .env existe e chaves não preenchidas\n"
	@printf "  \033[36m  export-env\033[0m       Instrução para carregar .env no terminal atual\n"
	@printf "  \033[36m  pull-memory\033[0m        Sincronizar memória global para o repositório local\n"
	@printf "  \033[36m  push-memory\033[0m        Sincronizar memória local para o sistema global\n"
	@printf "  \033[36m  jail-setup\033[0m         Instalar e configurar o ai-jail (sandbox de IA)\n"
	@printf "  \033[36m  jail-openclaude\033[0m    Iniciar OpenClaude isolado dentro do ai-jail\n"
	@printf "  \033[36m  jail-gemini\033[0m        Iniciar Gemini CLI isolado dentro do ai-jail\n"
	@printf "\n"

# ==============================================================================
# 2. DOCKER & INFRAESTRUTURA
# ==============================================================================

dev: ## Build e start do ambiente de desenvolvimento
	@if [ -f "./build.sh" ]; then ./build.sh build dev; else $(COMPOSE_CMD) up -d --build; fi

prod: ## Build e start do ambiente de produção
	@if [ -f "./build.sh" ]; then ./build.sh build prod; else $(COMPOSE_CMD) up -d --build; fi

start: ## Iniciar containers de desenvolvimento
	@if [ -f "./build.sh" ]; then ./build.sh start dev; else $(COMPOSE_CMD) up -d; fi

start-prod: ## Iniciar containers de produção
	@if [ -f "./build.sh" ]; then ./build.sh start prod; else $(COMPOSE_CMD) up -d; fi

stop: ## Parar containers de desenvolvimento
	@if [ -f "./build.sh" ]; then ./build.sh stop dev; else $(COMPOSE_CMD) down; fi

stop-prod: ## Parar containers de produção
	@if [ -f "./build.sh" ]; then ./build.sh stop prod; else $(COMPOSE_CMD) down; fi

restart: ## Reiniciar containers de desenvolvimento
	@if [ -f "./build.sh" ]; then ./build.sh restart dev; else $(COMPOSE_CMD) restart; fi

restart-prod: ## Reiniciar containers de produção
	@if [ -f "./build.sh" ]; then ./build.sh restart prod; else $(COMPOSE_CMD) restart; fi

logs: ## Ver logs de desenvolvimento
	@if [ -f "./build.sh" ]; then ./build.sh logs dev; else $(COMPOSE_CMD) logs -f; fi

logs-prod: ## Ver logs de produção
	@if [ -f "./build.sh" ]; then ./build.sh logs prod; else $(COMPOSE_CMD) logs -f; fi

status: ## Status de todos os containers
	@if [ -f "./build.sh" ]; then ./build.sh status; else $(COMPOSE_CMD) ps; fi

health: ## Verificar saúde da aplicação
	@if [ -f "./build.sh" ]; then ./build.sh health; else curl -fsS http://localhost:8000/livez || echo "Aplicação offline"; fi

clean: ## Limpar recursos Docker
	@if [ -f "./build.sh" ]; then ./build.sh cleanup; else docker compose down --remove-orphans; fi

clean-cache: ## Limpar cache de build Docker
	@echo "🧹 Limpando cache de build Docker..."
	@docker builder prune -f
	@docker system prune -f
	@echo "✅ Cache limpo"

clean-all: ## Limpar containers e volume do banco deste projeto
	@if [ -f "./build.sh" ]; then ./build.sh clean-all; else docker compose down -v; fi

# ==============================================================================
# 3. DESENVOLVIMENTO LOCAL & QUALIDADE (Zero-Turn)
# ==============================================================================

lint: ## Verificar código do backend com Ruff e contrato de camadas (import-linter)
	cd backend && uv run ruff check .
	cd backend && uv run lint-imports

openapi: ## Exportar contrato OpenAPI 3.1 para docs/api/openapi.json
	mkdir -p docs/api
	cd backend && DJANGO_SETTINGS_MODULE=config.settings_test uv run python manage.py spectacular --settings=config.settings_test --format openapi-json --file ../docs/api/openapi.json

typecheck: ## Verificar tipos do backend com ty
	cd backend && uv run ty check

test: ## Executar testes do backend (pytest) e frontend (Angular)
	cd backend && DJANGO_SETTINGS_MODULE=config.settings_test uv run pytest --ds=config.settings_test -n auto --cov --cov-fail-under=80
	cd frontend && npm run test:ci

# ==============================================================================
# 5. AMBIENTE DE IA, HARNESS & MCPS
# ==============================================================================

check-node:
	@command -v node >/dev/null 2>&1 || (echo "Node.js não encontrado. Instale Node.js 18+." && exit 1)
	@command -v npm >/dev/null 2>&1 || (echo "npm não encontrado." && exit 1)

check-python:
	@command -v python3 >/dev/null 2>&1 || (echo "Python 3 não encontrado. Instale Python 3.9+." && exit 1)

check-pip:
	@python3 -m pip --version >/dev/null 2>&1 || (echo "pip não encontrado para python3." && exit 1)

setup-node: ## Instalar pacotes npm globais necessários (MCPs)
	@echo "Instalando pacotes npm globais dos MCPs..."
	@npm install -g $(NODE_NPX_PACKAGES)

setup-python: ## Instalar mempalace via pip
	@echo "Instalando MemPalace via pip..."
	@python3 -m pip install --upgrade pip
	@python3 -m pip install mempalace

install-browsers: ## Instalar browsers do Playwright
	@echo "Instalando browsers do Playwright..."
	@npx -y playwright install

env: ## Criar arquivo .env baseado no .env.example se não existir
	@if [ ! -f $(ENV_EXAMPLE_FILE) ]; then \
		echo "❌ Erro: $(ENV_EXAMPLE_FILE) não encontrado no repositório."; \
		exit 1; \
	fi
	@if [ -f $(ENV_FILE) ]; then \
		echo "ℹ️  $(ENV_FILE) já existe. Nenhuma alteração feita."; \
	else \
		cp $(ENV_EXAMPLE_FILE) $(ENV_FILE); \
		echo "✅ Arquivo $(ENV_FILE) criado a partir de $(ENV_EXAMPLE_FILE)."; \
		echo "📝 Edite o arquivo $(ENV_FILE) e configure as variáveis de ambiente necessárias."; \
	fi

check-env: ## Verificar se o .env existe e se há chaves não preenchidas
	@if [ ! -f $(ENV_FILE) ]; then \
		echo "❌ Erro: $(ENV_FILE) não encontrado. Execute 'make env' primeiro."; \
		exit 1; \
	fi
	@echo "🔍 Verificando chaves não preenchidas no $(ENV_FILE)..."
	@UNFILLED=$$(grep -i "your_" $(ENV_FILE) | cut -d= -f1 | tr -d ' '); \
	if [ -n "$$UNFILLED" ]; then \
		echo ""; \
		echo "⚠️  As seguintes variáveis ainda possuem valores placeholder:"; \
		echo "$$UNFILLED" | while IFS= read -r var; do echo "   • $$var"; done; \
		echo ""; \
	else \
		echo "✅ Todas as variáveis do $(ENV_FILE) estão preenchidas."; \
	fi

clean-env: ## Remover o arquivo .env atual
	@rm -f $(ENV_FILE)
	@echo "Arquivo $(ENV_FILE) removido."

export-env: ## Instrução para carregar variáveis de ambiente no shell
	@echo "⚠️  O Makefile não pode modificar seu terminal atual diretamente."
	@echo "👉 Para carregar as variáveis no seu shell, execute:"
	@echo ""
	@echo "   source scripts/load-env.sh"
	@echo ""

jail-setup: ## Instalar e configurar o ai-jail (sandbox para agentes de IA)
	@if [ -f "scripts/setup-ai-jail.sh" ]; then bash scripts/setup-ai-jail.sh; else echo "ai-jail pronto. Use 'make jail-openclaude' ou 'make jail-gemini'."; fi

jail-openclaude: ## Iniciar OpenClaude isolado dentro do sandbox ai-jail
	@ai-jail openclaude

jail-gemini: ## Iniciar Gemini CLI isolado dentro do sandbox ai-jail
	@ai-jail gemini-cli

pull-memory: ## Sincronizar memória global para o repositório local (Gemini + OpenClaude)
	@if [ -f ".gemini/sync-memory.sh" ]; then bash .gemini/sync-memory.sh pull; fi
	@if [ -f ".claude/sync-claude-memory.sh" ]; then bash .claude/sync-claude-memory.sh pull; fi

push-memory: ## Sincronizar memória local para o sistema global (Gemini + OpenClaude)
	@if [ -f ".gemini/sync-memory.sh" ]; then bash .gemini/sync-memory.sh push; fi
	@if [ -f ".claude/sync-claude-memory.sh" ]; then bash .claude/sync-claude-memory.sh push; fi

setup: check-node setup-node install-browsers env check-env ## Instalar dependências, MCPs, browsers e configurar .env
	@echo ""
	@echo "=================================================================================="
	@echo " ✅ Setup completo do Backend e Harness de IA concluído!"
	@echo " Para carregar as variáveis no seu shell atual, execute:"
	@echo ""
	@echo "      make export-env"
	@echo "=================================================================================="

test-e2e: ## Executar testes End-to-End com Playwright
	cd ./frontend && npx playwright test
