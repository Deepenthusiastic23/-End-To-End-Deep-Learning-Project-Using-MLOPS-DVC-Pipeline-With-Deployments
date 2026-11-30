# Image Classifier: End-to-End MLOps (DVC + MLflow + Docker + AWS + Azure)

PyTorch transfer learning (ResNet18, ants vs bees) wrapped in a reproducible **DVC pipeline**,
tracked with **MLflow**, served by **FastAPI**, and shipped through **GitHub Actions** to
**AWS (ECR + App Runner)** and **Azure (ACR + Web App for Containers)**.

```
 git push ─► CI (ruff, pytest, dvc dag) ─► CD ─┬─► dvc pull model ─► docker build ─► ECR ─► App Runner   (AWS)
                                                └─► dvc pull model ─► docker build ─► ACR ─► Web App     (Azure)

 dvc repro:  data_ingestion ─► prepare_base_model ─► training ─► evaluation (scores.json)
```

## 1. Local run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
bash scripts/setup_dvc_remote.sh <your-s3-bucket>   # git init + dvc init + remote
dvc repro                       # runs all 4 stages (cached on re-run)
dvc metrics show                # accuracy / f1
dvc params diff                 # after editing params.yaml
mlflow ui                       # http://127.0.0.1:5000  (runs in ./mlruns)
dvc push && git add . && git commit -m "pipeline + model v1"
```
Experiment loop: edit `params.yaml` (e.g. `EPOCHS: 10`, `FREEZE_BACKBONE: false`) → `dvc repro`
→ only affected stages re-run → `dvc metrics diff` to compare.

## 2. Serve locally
```bash
uvicorn imgclf.app:app --port 8080
curl -F "file=@artifacts/data_ingestion/hymenoptera_data/val/ants/<any>.jpg" localhost:8080/predict
# Docker
docker build -t imgclf . && docker run -p 8080:8080 imgclf
```

## 3. Deploy to AWS
```bash
bash scripts/provision_aws.sh <unique-bucket>     # S3, ECR, IAM role; prints the App Runner command
```
GitHub secrets: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`.
Run **CD - AWS** once → run the printed `aws apprunner create-service ...` → every later push
to `main` pushes a new `:latest` and App Runner redeploys automatically.

## 4. Deploy to Azure
```bash
bash scripts/provision_azure.sh <unique-acr> <unique-webapp>
```
Add the secrets it prints (`ACR_*`, `AZURE_WEBAPP_*`) plus the AWS_* ones used for `dvc pull`
(or switch the DVC remote to Azure Blob; see comments in `cd-azure.yaml`).
Run **CD - Azure**; the app is at `https://<webapp>.azurewebsites.net/health`.

## 5. Production hardening checklist
- Use **OIDC** (`aws-actions/configure-aws-credentials` with `role-to-assume`, `azure/login` with federated credentials) instead of long-lived keys.
- Remote MLflow (DagsHub / Azure ML / self-hosted): set `MLFLOW_TRACKING_URI` + credentials as secrets.
- Add a **metric gate** in CD (fail if `scores.json` accuracy < threshold) before building the image.
- Pin base image digests, scan images (Trivy), tag images by git SHA (already done) and roll back by redeploying an old SHA.
- Add monitoring: App Runner / Azure Monitor logs + request latency/error alerts; log prediction confidence for drift checks.
- Swap the dataset: change `source_url`, `data_dir`, `NUM_CLASSES` (folder layout `train/<class>/`, `val/<class>/`).
