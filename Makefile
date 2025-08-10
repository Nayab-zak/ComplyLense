.PHONY: dev-up dev-down seed fmt lint

dev-up:
	docker compose -f infra/docker/docker-compose.mini.yml up -d --build

dev-down:
	docker compose -f infra/docker/docker-compose.mini.yml down -v

fmt:
	python -m pip install black && black .

lint:
	python -m pip install ruff && ruff check .
