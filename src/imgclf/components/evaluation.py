import mlflow
import torch
from sklearn.metrics import accuracy_score, f1_score
from torch.utils.data import DataLoader
from torchvision import datasets

from imgclf.components.tracking import init_mlflow
from imgclf.config import EvaluationConfig
from imgclf.model import build_model, eval_transform
from imgclf.utils import get_logger, save_json

log = get_logger()


class Evaluator:
    def __init__(self, cfg: EvaluationConfig) -> None:
        self.cfg = cfg

    @torch.no_grad()
    def run(self) -> dict:
        c = self.cfg
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        ds = datasets.ImageFolder(c.data_dir / "val", eval_transform(c.image_size))
        dl = DataLoader(ds, batch_size=c.batch_size, num_workers=0)

        model = build_model(c.num_classes, freeze_backbone=False, pretrained=False)
        model.load_state_dict(torch.load(c.trained_model_path, map_location="cpu"))
        model.to(device).eval()

        y_true, y_pred = [], []
        for x, y in dl:
            y_pred += model(x.to(device)).argmax(1).cpu().tolist()
            y_true += y.tolist()

        scores = {
            "accuracy": round(accuracy_score(y_true, y_pred), 4),
            "f1_macro": round(f1_score(y_true, y_pred, average="macro"), 4),
        }
        save_json(c.metrics_path, scores)  # DVC metrics file
        init_mlflow()
        with mlflow.start_run(run_name="evaluate"):
            mlflow.log_metrics(scores)
        log.info("Evaluation: %s", scores)
        return scores
