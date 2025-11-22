import sys
import os
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from src.exception import CustomException
from src.logger import logging
from src.constant import *
from src.utils.main_utils import MainUnits


class DataPreprocessor:

    def __init__(self):
        self.utils = MainUnits()

    def get_preprocessor_object(self):
        """Creates the preprocessing pipeline"""

        try:
            logging.info("Creating preprocessing pipeline...")

            # dataset columns
            categorical_cols = ["name", "city"]
            numerical_cols = ["age"]

            # numerical pipeline
            num_pipeline = Pipeline(
                steps=[
                    ("scaler", StandardScaler())
                ]
            )

            # categorical pipeline
            cat_pipeline = Pipeline(
                steps=[
                    ("onehot", OneHotEncoder(handle_unknown="ignore"))
                ]
            )

            # combine pipelines
            preprocessor = ColumnTransformer(
                transformers=[
                    ("num", num_pipeline, numerical_cols),
                    ("cat", cat_pipeline, categorical_cols),
                ]
            )

            logging.info("Preprocessor pipeline created successfully.")
            return preprocessor

        except Exception as e:
            raise CustomException(e, sys)

    def save_preprocessor(self, file_path, obj):
        """Save preprocessor"""
        try:
            self.utils.save_object(
                file_path=file_path,
                obj=obj
            )
        except Exception as e:
            raise CustomException(e, sys)
