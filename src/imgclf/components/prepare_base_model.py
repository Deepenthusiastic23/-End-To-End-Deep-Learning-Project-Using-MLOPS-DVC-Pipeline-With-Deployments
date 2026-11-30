import torch

from imgclf.config import PrepareBaseModelConfig
from imgclf.model import build_model
from imgclf.utils import get_logger

log = get_logger()


class PrepareBaseModel:
    def __init__(self, cfg: PrepareBaseModelConfig) -> None:
        self.cfg = cfg

    def run(self) -> None:
        model = build_model(self.cfg.num_classes, self.cfg.freeze_backbone, pretrained=True)
        torch.save(model.state_dict(), self.cfg.base_model_path)
        trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
        log.info("Saved base model -> %s (trainable params: %d)", self.cfg.base_model_path, trainable)
