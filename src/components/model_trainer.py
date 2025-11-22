import sys
import os
import numpy as np
from typing import Dict
from dataclasses import dataclass
from sklearn.metrics import accuracy_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier

from src.constant import *
from src.exception import CustomException
from src.logger import logging
from src.utils.main_utils import MainUnits


@dataclass
class ModelTrainerConfig:
    trained_model_path: str = os.path.join(artifact_folder, 'model.pkl')
    model_config_file_path: str = os.path.join('config', 'model.yaml')


class ModelTrainer:
    def __init__(self):
        self.config = ModelTrainerConfig()
        self.utils = MainUnits()

        # Model list
        self.models = {
            "XGBClassifier": XGBClassifier(),
            "GradientBoostingClassifier": GradientBoostingClassifier(),
            "SVC": SVC(probability=True),
            "RandomForestClassifier": RandomForestClassifier()
        }

    # ----------------------------------------------------------
    def evaluate_models(self, x, y, models: Dict):
        """Train all models on small dataset (no train/test split)."""
        try:
            scores = {}
            for name, model in models.items():
                model.fit(x, y)
                pred = model.predict(x)
                acc = accuracy_score(y, pred)
                scores[name] = acc
                logging.info(f"{name} → Accuracy: {acc:.3f}")
            return scores

        except Exception as e:
            raise CustomException(e, sys)

    # ----------------------------------------------------------
    def get_best_model(self, x_train, y_train):
        try:
            report = self.evaluate_models(x_train, y_train, self.models)
            best_name = max(report, key=report.get)
            best_score = report[best_name]
            best_model = self.models[best_name]

            logging.info(f"Best Model → {best_name} | Score: {best_score:.3f}")
            return best_name, best_model, best_score

        except Exception as e:
            raise CustomException(e, sys)

    # ----------------------------------------------------------
    def finetune_best_model(self, model, model_name, x_train, y_train):
        """Fine-tune best model (safe for small dataset)."""
        try:
            config = self.utils.read_yaml_file(self.config.model_config_file_path)
            params = config["model_selection"]["model"][model_name]["search_param_grid"]

            cv = StratifiedKFold(n_splits=2, shuffle=True, random_state=42)

            search = GridSearchCV(
                estimator=model,
                param_grid=params,
                cv=cv,
                n_jobs=-1,
                verbose=1
            )

            search.fit(x_train, y_train)

            best_params = search.best_params_
            logging.info(f"Fine-tuned Params: {best_params}")

            model.set_params(**best_params)

            return model

        except Exception as e:
            raise CustomException(e, sys)

    # ----------------------------------------------------------
    def initiate_model_trainer(self, train_array, test_array):
        try:
            logging.info("Splitting train/test arrays...")

            x_train = train_array[:, :-1]
            y_train = train_array[:, -1]
            x_test = test_array[:, :-1]
            y_test = test_array[:, -1]

            # Step 1: Select Best Model
            best_name, best_model, score = self.get_best_model(x_train, y_train)

            # Step 2: Fine-tuning
            best_model = self.finetune_best_model(best_model, best_name, x_train, y_train)

            # Step 3: Train Final Model
            best_model.fit(x_train, y_train)
            y_pred = best_model.predict(x_test)

            final_acc = accuracy_score(y_test, y_pred)
            logging.info(f"Final Accuracy: {final_acc:.3f}")

            # ⚠️ No accuracy threshold → Always save model
            os.makedirs(os.path.dirname(self.config.trained_model_path), exist_ok=True)
            self.utils.save_object(self.config.trained_model_path, best_model)

            logging.info("Model saved successfully.")
            return self.config.trained_model_path

        except Exception as e:
            raise CustomException(e, sys)
