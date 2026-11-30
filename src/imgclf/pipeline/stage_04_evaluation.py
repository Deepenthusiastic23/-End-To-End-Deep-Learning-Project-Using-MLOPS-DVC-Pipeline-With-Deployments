from imgclf.components.evaluation import Evaluator
from imgclf.config import ConfigurationManager

if __name__ == "__main__":
    Evaluator(ConfigurationManager().evaluation()).run()
