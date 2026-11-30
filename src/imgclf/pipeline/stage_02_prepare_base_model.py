from imgclf.components.prepare_base_model import PrepareBaseModel
from imgclf.config import ConfigurationManager

if __name__ == "__main__":
    PrepareBaseModel(ConfigurationManager().prepare_base_model()).run()
