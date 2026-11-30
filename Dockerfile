FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY requirements-serve.txt .
RUN pip install -r requirements-serve.txt

COPY setup.py params.yaml ./
COPY src ./src
RUN pip install --no-deps .

# Model artifacts are fetched with `dvc pull` in CI before the build
COPY artifacts/training ./artifacts/training

EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8080/health')"
CMD ["uvicorn", "imgclf.app:app", "--host", "0.0.0.0", "--port", "8080"]
