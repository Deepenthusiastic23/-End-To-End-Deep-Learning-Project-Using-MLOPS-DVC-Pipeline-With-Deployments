# End-to-End Image Classification with MLOps (DVC, MLflow, Docker, AWS, Azure)

[![CI](https://github.com/Deepenthusiastic23/-End-To-End-Deep-Learning-Project-Using-MLOPS-DVC-Pipeline-With-Deployments/actions/workflows/ci.yaml/badge.svg)](https://github.com/Deepenthusiastic23/-End-To-End-Deep-Learning-Project-Using-MLOPS-DVC-Pipeline-With-Deployments/actions/workflows/ci.yaml)

An end-to-end deep learning project that goes from raw data to a served model API.
It uses a reproducible **DVC pipeline**, **MLflow** experiment tracking, a **FastAPI** inference service,
a **Docker** image, **GitHub Actions** CI, and ready-made CD workflows for
**AWS (ECR + App Runner)** and **Azure (ACR + Web App)**.

## Results

| Metric | Value |
|---|---|
| Validation accuracy | 93.5% |
| F1 (macro) | 0.934 |

Model: ResNet18 (transfer learning, PyTorch) trained on the ants vs bees dataset (about 400 images).
Training takes about 2 minutes on a laptop CPU.

### Model serving (FastAPI)

<img width="1065" height="855" alt="FastAPI predict response" src="https://github.com/user-attachments/assets/bfe1a30a-77ab-46b8-8c29-70bf0b6b0e82" />

Example response from `POST /predict`:

```json
{
  "label": "ants",
  "confidence": 0.8412,
  "probabilities": { "ants": 0.8412, "bees": 0.1588 }
}
```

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
re-runs only the stages that are affected. Hyperparameters (epochs, learning rate, image size,
batch size, backbone freezing) live in `params.yaml`.

## Tech stack

| Area | Tools |
|---|---|
| Deep learning | PyTorch, torchvision |
| Pipeline and data versioning | DVC |
| Experiment tracking | MLflow (SQLite backend) |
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
git clone https://github.com/Deepenthusiastic23/-End-To-End-Deep-Learning-Project-Using-MLOPS-DVC-Pipeline-With-Deployments.git imgclf-mlops
cd imgclf-mlops
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

dvc repro                 # runs the full pipeline (downloads data, trains, evaluates)
dvc metrics show          # accuracy and F1
```

Track experiments with MLflow:

```powershell
mlflow ui --backend-store-uri sqlite:///mlflow.db     # http://127.0.0.1:5000
```

In the MLflow UI, switch to the **Model training** view, open the `imgclf` experiment and compare the `train` and `evaluate` runs.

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

The image copies the trained model from `artifacts/training`, so run `dvc repro` first.
Verified locally: the image builds and serves predictions at `http://127.0.0.1:8080/docs`.

## CI/CD

- **CI** (`ci.yaml`): lint with ruff, run pytest and validate the DVC DAG on every push.
- **CD** (`cd-aws.yaml`, `cd-azure.yaml`): build the image and deploy to AWS App Runner or Azure Web App.
  These workflows are included but disabled, because they need cloud credentials and a shared DVC
  remote (for example S3). Provisioning helpers are in `scripts/`.

## Limitations

- The dataset is small (about 400 images), so the metrics are indicative, not production grade.
- Accuracy is measured on the validation split that ships with the dataset. The best epoch is also
  picked on that split, so the number is slightly optimistic. A separate held-out test set would fix this.
- The DVC remote is a local folder by default. Point it to S3 or Azure Blob for team use or cloud deploys.
- The app has not been deployed to AWS or Azure yet.

## Roadmap

- [ ] Move the DVC remote to S3 or Azure Blob
- [ ] Deploy the container to AWS App Runner or Azure Web App and add the live URL here
- [ ] Add a held-out test set and a metric gate in CD
- [ ] Add request logging and basic monitoring
