LANGUAGE ?= en
export LANGUAGE
export TRACE_ID
DC = docker compose --progress quiet
.PHONY: demo test down build bao

build:
	@$(DC) build

demo: build
	@$(DC) run --rm lab python demo.py

bao:
	@$(DC) -f compose.yaml -f compose.bao.yaml run --build --rm lab python bao_lab.py

test: build
	@$(DC) run --rm lab sh -ec 'ruff check . && ruff format --check . && ty check . && pytest -q'

down:
	@$(DC) down --volumes
