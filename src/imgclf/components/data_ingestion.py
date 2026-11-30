import urllib.request
import zipfile

from imgclf.config import DataIngestionConfig
from imgclf.utils import get_logger

log = get_logger()


class DataIngestion:
    def __init__(self, cfg: DataIngestionConfig) -> None:
        self.cfg = cfg

    def download(self) -> None:
        if self.cfg.local_data_file.exists():
            log.info("Zip already present, skipping download")
            return
        log.info("Downloading %s", self.cfg.source_url)
        urllib.request.urlretrieve(self.cfg.source_url, self.cfg.local_data_file)

    def extract(self) -> None:
        with zipfile.ZipFile(self.cfg.local_data_file) as z:
            z.extractall(self.cfg.unzip_dir)
        self.cfg.local_data_file.unlink()  # keep only extracted data as the DVC output
        log.info("Extracted to %s", self.cfg.data_dir)
