from imgclf.components.data_ingestion import DataIngestion
from imgclf.config import ConfigurationManager

if __name__ == "__main__":
    di = DataIngestion(ConfigurationManager().data_ingestion())
    di.download()
    di.extract()
