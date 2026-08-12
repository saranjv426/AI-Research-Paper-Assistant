.PHONY: install dev-api dev-ui test lint docker-up

install:
	pip install -e ".[dev]"

dev-api:
	uvicorn research_assistant.api:app --reload --host 0.0.0.0 --port 8000

dev-ui:
	streamlit run app/streamlit_app.py

test:
	pytest

lint:
	ruff check .

docker-up:
	docker compose up --build
