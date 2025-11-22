import sys
import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import RobustScaler
from sklearn.pipeline import Pipeline
from dataclasses import dataclass
from src.components.preprocessor import DataPreprocessor
from src.constant import TARGET_COLUMN
from src.exception import CustomException
from src.logger import logging
from src.utils.main_utils import MainUnits


@dataclass
class DataTransformationConfig:
    artifact_dir = "artifacts"
    transformed_train_file_path = os.path.join(artifact_dir, "train.npy")
    transformed_test_file_path = os.path.join(artifact_dir, "test.npy")
    transformed_object_file_path = os.path.join(artifact_dir, "preprocessor.pkl")


class DataTransformation:
    def __init__(self, feature_store_file_path):
        self.feature_store_file_path = feature_store_file_path
        self.data_transformation_config = DataTransformationConfig()
        self.utils = MainUnits()

    @staticmethod
    def get_data(feature_store_file_path):
        try:
            data = pd.read_csv(feature_store_file_path)
            return data
        except Exception as e:
            raise CustomException(e, sys)
    

    def get_data_transformer_objects(self):
        """Preprocessing Pipeline"""
        try:
            preprocessor = Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="constant", fill_value=0)),
                    ("scaler", RobustScaler())
                ]
            )
            return preprocessor

        except Exception as e:
            raise CustomException(e, sys)


    def initiate_data_transformation(self):
        """Main Function"""
        logging.info("Starting data transformation")

        try:
            df = self.get_data(self.feature_store_file_path)

            if TARGET_COLUMN not in df.columns:
                raise ValueError(f"Target column '{TARGET_COLUMN}' not found in CSV")

            # Drop non-numeric columns (name, city)
            drop_cols = [TARGET_COLUMN]

            for col in ["name", "city"]:
                if col in df.columns:
                    drop_cols.append(col)

            X = df.drop(drop_cols, axis=1)
            y = df[TARGET_COLUMN]

            # Split
            x_train, x_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )

            preprocessor = self.get_data_transformer_objects()

            x_train_scaled = preprocessor.fit_transform(x_train)
            x_test_scaled = preprocessor.transform(x_test)

            preprocessor_path = self.data_transformation_config.transformed_object_file_path
            os.makedirs(os.path.dirname(preprocessor_path), exist_ok=True)

            # Save preprocessor
            self.utils.save_object(preprocessor_path, preprocessor)

            # Combine arrays
            train_arr = np.c_[x_train_scaled, np.array(y_train)]
            test_arr = np.c_[x_test_scaled, np.array(y_test)]

            return train_arr, test_arr, preprocessor_path

        except Exception as e:
            raise CustomException(e, sys)
