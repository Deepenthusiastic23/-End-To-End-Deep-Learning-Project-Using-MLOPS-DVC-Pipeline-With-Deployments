from imgclf.components.training import Trainer
from imgclf.config import ConfigurationManager

if __name__ == "__main__":
    Trainer(ConfigurationManager().training()).run()
