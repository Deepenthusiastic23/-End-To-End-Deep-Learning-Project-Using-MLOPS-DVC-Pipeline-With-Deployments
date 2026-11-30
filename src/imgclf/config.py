from dataclasses import dataclass
from pathlib import Path

from imgclf.utils import create_dirs, read_yaml

CONFIG_FILE = Path("config/config.yaml")
PARAMS_FILE = Path("params.yaml")


@dataclass(frozen=True)
class DataIngestionConfig:
    root_dir: Path
    source_url: str
    local_data_file: Path
    unzip_dir: Path
    data_dir: Path


@dataclass(frozen=True)
class PrepareBaseModelConfig:
    root_dir: Path
    base_model_path: Path
    num_classes: int
    freeze_backbone: bool


@dataclass(frozen=True)
class TrainingConfig:
    root_dir: Path
    data_dir: Path
    base_model_path: Path
    trained_model_path: Path
    class_names_path: Path
    num_classes: int
    freeze_backbone: bool
    image_size: int
    batch_size: int
    epochs: int
    learning_rate: float
    seed: int


@dataclass(frozen=True)
class EvaluationConfig:
    data_dir: Path
    trained_model_path: Path
    class_names_path: Path
    metrics_path: Path
    num_classes: int
    image_size: int
    batch_size: int
    seed: int


class ConfigurationManager:
    def __init__(self) -> None:
        self.config = read_yaml(CONFIG_FILE)
        self.params = read_yaml(PARAMS_FILE)
        create_dirs([self.config["artifacts_root"]])

    def data_ingestion(self) -> DataIngestionConfig:
        c = self.config["data_ingestion"]
        create_dirs([c["root_dir"]])
        return DataIngestionConfig(
            root_dir=Path(c["root_dir"]),
            source_url=c["source_url"],
            local_data_file=Path(c["local_data_file"]),
            unzip_dir=Path(c["unzip_dir"]),
            data_dir=Path(c["data_dir"]),
        )

    def prepare_base_model(self) -> PrepareBaseModelConfig:
        c = self.config["prepare_base_model"]
        create_dirs([c["root_dir"]])
        return PrepareBaseModelConfig(
            root_dir=Path(c["root_dir"]),
            base_model_path=Path(c["base_model_path"]),
            num_classes=self.params["NUM_CLASSES"],
            freeze_backbone=self.params["FREEZE_BACKBONE"],
        )

    def training(self) -> TrainingConfig:
        c, p = self.config["training"], self.params
        create_dirs([c["root_dir"]])
        return TrainingConfig(
            root_dir=Path(c["root_dir"]),
            data_dir=Path(self.config["data_ingestion"]["data_dir"]),
            base_model_path=Path(self.config["prepare_base_model"]["base_model_path"]),
            trained_model_path=Path(c["trained_model_path"]),
            class_names_path=Path(c["class_names_path"]),
            num_classes=p["NUM_CLASSES"],
            freeze_backbone=p["FREEZE_BACKBONE"],
            image_size=p["IMAGE_SIZE"],
            batch_size=p["BATCH_SIZE"],
            epochs=p["EPOCHS"],
            learning_rate=p["LEARNING_RATE"],
            seed=p["SEED"],
        )

    def evaluation(self) -> EvaluationConfig:
        p = self.params
        return EvaluationConfig(
            data_dir=Path(self.config["data_ingestion"]["data_dir"]),
            trained_model_path=Path(self.config["training"]["trained_model_path"]),
            class_names_path=Path(self.config["training"]["class_names_path"]),
            metrics_path=Path(self.config["evaluation"]["metrics_path"]),
            num_classes=p["NUM_CLASSES"],
            image_size=p["IMAGE_SIZE"],
            batch_size=p["BATCH_SIZE"],
            seed=p["SEED"],
        )
