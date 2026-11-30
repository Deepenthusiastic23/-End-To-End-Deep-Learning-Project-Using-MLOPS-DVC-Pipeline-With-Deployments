import os

import mlflow


def init_mlflow(experiment: str = "imgclf") -> None:
    """Uses MLFLOW_TRACKING_URI (DagsHub / Azure ML / self-hosted) or falls back to ./mlruns."""
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
    mlflow.set_experiment(experiment)
