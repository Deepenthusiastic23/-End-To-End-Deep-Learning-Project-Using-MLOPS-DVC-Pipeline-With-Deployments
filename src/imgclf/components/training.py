import random

import mlflow
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision import datasets

from imgclf.components.tracking import init_mlflow
from imgclf.config import TrainingConfig
from imgclf.model import build_model, eval_transform, train_transform
from imgclf.utils import get_logger, save_json

log = get_logger()


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


class Trainer:
    def __init__(self, cfg: TrainingConfig) -> None:
        self.cfg = cfg
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    def _loaders(self):
        c = self.cfg
        train_ds = datasets.ImageFolder(c.data_dir / "train", train_transform(c.image_size))
        val_ds = datasets.ImageFolder(c.data_dir / "val", eval_transform(c.image_size))
        if len(train_ds.classes) != c.num_classes:
            raise ValueError(f"params.NUM_CLASSES={c.num_classes} but found {train_ds.classes}")
        train_dl = DataLoader(train_ds, batch_size=c.batch_size, shuffle=True, num_workers=0)
        val_dl = DataLoader(val_ds, batch_size=c.batch_size, num_workers=0)
        return train_ds.classes, train_dl, val_dl

    @torch.no_grad()
    def _validate(self, model, loader, criterion):
        model.eval()
        loss_sum, correct, total = 0.0, 0, 0
        for x, y in loader:
            x, y = x.to(self.device), y.to(self.device)
            out = model(x)
            loss_sum += criterion(out, y).item() * x.size(0)
            correct += (out.argmax(1) == y).sum().item()
            total += x.size(0)
        return loss_sum / total, correct / total

    def run(self) -> None:
        c = self.cfg
        seed_everything(c.seed)
        classes, train_dl, val_dl = self._loaders()

        model = build_model(c.num_classes, c.freeze_backbone, pretrained=False)
        model.load_state_dict(torch.load(c.base_model_path, map_location="cpu"))
        model.to(self.device)

        criterion = nn.CrossEntropyLoss()
        optimizer = torch.optim.Adam((p for p in model.parameters() if p.requires_grad), lr=c.learning_rate)

        init_mlflow()
        with mlflow.start_run(run_name="train"):
            mlflow.log_params({k: getattr(c, k) for k in
                               ("image_size", "batch_size", "epochs", "learning_rate", "freeze_backbone", "seed")})
            best_acc = -1.0
            for epoch in range(1, c.epochs + 1):
                model.train()
                running, n = 0.0, 0
                for x, y in train_dl:
                    x, y = x.to(self.device), y.to(self.device)
                    optimizer.zero_grad()
                    loss = criterion(model(x), y)
                    loss.backward()
                    optimizer.step()
                    running += loss.item() * x.size(0)
                    n += x.size(0)
                val_loss, val_acc = self._validate(model, val_dl, criterion)
                mlflow.log_metrics({"train_loss": running / n, "val_loss": val_loss, "val_acc": val_acc}, step=epoch)
                log.info("epoch %d/%d train_loss=%.4f val_loss=%.4f val_acc=%.4f",
                         epoch, c.epochs, running / n, val_loss, val_acc)
                if val_acc > best_acc:
                    best_acc = val_acc
                    torch.save(model.state_dict(), c.trained_model_path)
            save_json(c.class_names_path, {"classes": classes})
            mlflow.log_metric("best_val_acc", best_acc)
            mlflow.log_artifact(str(c.class_names_path))
        log.info("Best val_acc=%.4f, model saved to %s", best_acc, c.trained_model_path)
