.PHONY: up down logs pull-model test

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f --tail=200

# Usage: make pull-model MODEL=qwen2.5-coder:7b
pull-model:
	@if [ -z "$(MODEL)" ]; then echo "Set MODEL=<model_name>, e.g. MODEL=qwen2.5-coder:7b"; exit 1; fi
	docker compose up -d ollama
	cid=$$(docker ps -qf name=ollama-option-a-docker-ollama-1 || docker ps -qf name=ollama-1 || docker ps -qf name=ollama); \	echo "Pulling model $$MODEL into container $$cid..."; \	docker exec -it $$cid ollama pull $(MODEL)

test:
	bash scripts/test_ollama_api.sh && bash scripts/test_codegen_service.sh
