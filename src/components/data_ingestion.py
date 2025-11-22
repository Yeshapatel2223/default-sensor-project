import sys
import os
import numpy as np
import pandas as pd
from pymongo import MongoClient
from src.exception import CustomException
from src.logger import logging
from src.utils import main_utils
from src.constant import artifact_folder, MONGO_DB_URL
from dataclasses import dataclass


@dataclass
class DataIngestionConfig:
    artifact_folder: str = os.path.join(artifact_folder)
    feature_store_file_path: str = os.path.join("artifacts", "feature_store", "feature_data.csv")
    raw_data_path: str = os.path.join("artifacts", "raw.csv")


class DataIngestion:
    def __init__(self):
        self.data_ingestion_config = DataIngestionConfig()
        self.utils = main_utils

    def export_collection_as_dataframe(self, collection_name, db_name):
        try:
            mongo_client = MongoClient(MONGO_DB_URL)
            collection = mongo_client[db_name][collection_name]
            df = pd.DataFrame(list(collection.find()))

            if '_id' in df.columns.to_list():
                df = df.drop(columns=['_id'], axis=1)

            df.replace({'na': np.nan}, inplace=True)
            return df

        except Exception as e:
            raise CustomException(e, sys)

    def export_data_into_feature_store_file_path(self):
        try:
            logging.info("Exporting data into feature store file path started")

            # Check if RAW file exists
            if not os.path.exists(self.data_ingestion_config.raw_data_path):
                raise FileNotFoundError(f"File not found: {self.data_ingestion_config.raw_data_path}")

            data = pd.read_csv(self.data_ingestion_config.raw_data_path)

            feature_store_file_path = self.data_ingestion_config.feature_store_file_path
            os.makedirs(os.path.dirname(feature_store_file_path), exist_ok=True)
            data.to_csv(feature_store_file_path, index=False)

            logging.info(f"Feature store file saved at {feature_store_file_path}")
            return feature_store_file_path

        except Exception as e:
            raise CustomException(e, sys)

    def initiate_data_ingestion(self):
        logging.info("Entered initiate_data_ingestion method of DataIngestion class")

        try:
            feature_store_file_path = self.export_data_into_feature_store_file_path()
            logging.info("Data stored successfully into feature store")
            logging.info("Exited initiate_data_ingestion method of DataIngestion class")
            return feature_store_file_path

        except Exception as e:
            raise CustomException(e, sys)
