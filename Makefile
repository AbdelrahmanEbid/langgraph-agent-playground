.PHONY: help build up down restart logs clean scale test network cli-prompt cli-prompt-graph cli-smoke cli-smoke-todos cli-smoke-posts

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

build: network ## Build Docker images
	docker compose build

up: network ## Start all services
	docker compose up -d

down: ## Stop all services
	docker compose down

restart: down up ## Restart all services

logs: ## Show logs from all services
	docker compose logs -f

logs-api: ## Show logs from API service only
	docker compose logs -f agent_api

logs-db: ## Show logs from PostgreSQL service
	docker compose logs -f agent_postgres

logs-redis: ## Show logs from Redis service
	docker compose logs -f agent_redis

ps: ## Show running containers
	docker compose ps

clean: down ## Stop services and remove volumes
	docker compose down -v
	rm -rf src/.langgraph_api

rebuild: clean build up ## Clean rebuild and restart

scale: network ## Scale API instances (usage: make scale N=3)
	@docker compose up --scale agent_api=$(or $(N),3) -d
	@echo "Scaled agent_api to $(or $(N),3) instances"

test: ## Run tests in API container
	docker compose exec agent_api pytest

cli-prompt: ## Run one prompt against the local agent (usage: make cli-prompt PROMPT="list todos for user 5")
	@if [ -z "$(PROMPT)" ]; then echo 'Usage: make cli-prompt PROMPT="your prompt"'; exit 1; fi
	python -m scripts.cli.run_agent_prompt --prompt "$(PROMPT)"

cli-prompt-graph: ## Run one prompt against a specific graph (usage: make cli-prompt-graph GRAPH=post_agent PROMPT="search posts for love")
	@if [ -z "$(PROMPT)" ]; then echo 'Usage: make cli-prompt-graph GRAPH=todo_agent|post_agent PROMPT="your prompt"'; exit 1; fi
	@if [ -z "$(GRAPH)" ]; then echo 'Usage: make cli-prompt-graph GRAPH=todo_agent|post_agent PROMPT="your prompt"'; exit 1; fi
	python -m scripts.cli.run_agent_prompt --graph-id "$(GRAPH)" --prompt "$(PROMPT)"

cli-smoke: ## Run a small CLI smoke suite against the local agent API
	python -m scripts.cli.smoke_todos

cli-smoke-todos: ## Run todo-agent smoke suite
	python -m scripts.cli.smoke_todos

cli-smoke-posts: ## Run post-agent smoke suite
	python -m scripts.cli.smoke_posts

shell-api: ## Open shell in API container
	docker compose exec agent_api bash

shell-db: ## Open PostgreSQL shell
	docker compose exec agent_postgres psql -U langgraph -d langgraph

db-backup: ## Backup PostgreSQL database
	@mkdir -p backups
	docker compose exec -T agent_postgres pg_dump -U langgraph langgraph > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "Backup created in backups/ directory"

db-restore: ## Restore PostgreSQL database (usage: make db-restore FILE=backup.sql)
	@if [ -z "$(FILE)" ]; then echo "Usage: make db-restore FILE=backup.sql"; exit 1; fi
	docker compose exec -T agent_postgres psql -U langgraph -d langgraph < $(FILE)

health: ## Check service health
	@echo "=== Agent API ==="
	@docker compose ps agent_api
	@echo ""
	@echo "=== PostgreSQL ==="
	@docker compose exec agent_postgres pg_isready -U langgraph || echo "PostgreSQL not ready"
	@echo ""
	@echo "=== Redis ==="
	@docker compose exec agent_redis redis-cli ping || echo "Redis not ready"

dev: ## Start services in development mode with logs
	docker compose up

prod: build ## Start services in production mode (scaled)
	@make scale N=3
