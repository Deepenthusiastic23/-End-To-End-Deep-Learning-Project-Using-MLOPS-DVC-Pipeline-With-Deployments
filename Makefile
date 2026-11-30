.PHONY: install pipeline test lint serve docker-build docker-run
install:
	pip install -r requirements.txt
pipeline:
	dvc repro
test:
	pytest -q
lint:
	ruff check src tests
serve:
	uvicorn imgclf.app:app --host 0.0.0.0 --port 8080 --reload
docker-build:
	docker build -t imgclf:latest .
docker-run:
	docker run --rm -p 8080:8080 imgclf:latest
