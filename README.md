# End-to-End Image Classification with MLOps (DVC, MLflow, Docker, AWS, Azure)

An end-to-end deep learning project that goes from raw data to a served model API.
It uses a reproducible **DVC pipeline**, **MLflow** experiment tracking, a **FastAPI** inference service,
**GitHub Actions** CI, and ready-made CD workflows for **AWS (ECR + App Runner)** and **Azure (ACR + Web App)**.

## Results

| Metric | Value |
|---|---|
| Validation accuracy | 93.5% |
| F1 (macro) | 0.934 |

Model: ResNet18 (transfer learning, PyTorch) trained on the ants vs bees dataset.

### Model serving (FastAPI)

<img width="1065" height="855" alt="FastAPI predict response" src="https://github.com/user-attachments/assets/bfe1a30a-77ab-46b8-8c29-70bf0b6b0e82" />

## Pipeline

```
data_ingestion -> prepare_base_model -> training -> evaluation (scores.json)
```

| Stage | What it does |
|---|---|
| `data_ingestion` | Downloads and extracts the dataset |
| `prepare_base_model` | Loads pretrained ResNet18 and replaces the classifier head |
| `training` | Trains the model, logs params and metrics to MLflow |
| `evaluation` | Computes accuracy and F1, writes `scores.json` (DVC metrics) |

Each stage declares its code, data and parameters in `dvc.yaml`, so changing `params.yaml`
re-runs only the stages that are affected.

## Tech stack

| Area | Tools |
|---|---|
| Deep learning | PyTorch, torchvision |
| Pipeline and data versioning | DVC |
| Experiment tracking | MLflow |
| Serving | FastAPI, Uvicorn, Docker |
| CI | GitHub Actions (ruff, pytest, `dvc dag`) |
| CD (workflows included) | AWS ECR + App Runner, Azure ACR + Web App |

## Project structure

```
.
├── dvc.yaml                # pipeline stages
├── params.yaml             # hyperparameters
├── config/config.yaml      # paths and data source
├── src/imgclf/
│   ├── components/         # ingestion, base model, training, evaluation, MLflow
│   ├── pipeline/           # one entrypoint per DVC stage
│   ├── model.py            # model and transforms shared by train and serve
│   └── app.py              # FastAPI app (/health, /predict)
├── tests/                  # model and API tests
├── Dockerfile
├── scripts/                # AWS and Azure provisioning helpers
└── .github/workflows/      # ci.yaml, cd-aws.yaml, cd-azure.yaml
```

## Quick start (Windows PowerShell)

```powershell
git clone https://github.com/Deepenthusiastic23/-End-To-End-Deep-Learning-Project-Using-MLOPS-DVC-Pipeline-With-Deployments.git
cd -End-To-End-Deep-Learning-Project-Using-MLOPS-DVC-Pipeline-With-Deployments
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

dvc repro                 # runs the full pipeline
dvc metrics show          # accuracy and F1
```

Track experiments:

```powershell
mlflow ui --backend-store-uri sqlite:///mlflow.db     # http://127.0.0.1:5000
```

Serve the model:

```powershell
uvicorn imgclf.app:app --port 8080                    # http://127.0.0.1:8080/docs
```

Run tests and lint:

```powershell
pytest -q
ruff check src tests
```

## Docker

```powershell
docker build -t imgclf .
docker run -p 8080:8080 imgclf
```

The image expects the trained model in `artifacts/training`, so run `dvc repro` first.

## CI/CD

- **CI** (`ci.yaml`): lint with ruff, run pytest, validate the DVC DAG on every push.
- **CD** (`cd-aws.yaml`, `cd-azure.yaml`): build the image and deploy to AWS App Runner or Azure Web App.
  These workflows are included but disabled by default, because they need cloud credentials and a
  shared DVC remote (for example S3). Provisioning helpers are in `scripts/`.

## Notes

- Accuracy is measured on the validation split provided with the dataset.
- The DVC remote in this repo is local by default. Point it to S3 or Azure Blob for team use or cloud deploys.
