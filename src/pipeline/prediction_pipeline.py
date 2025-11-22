import os
import sys
import pandas as pd
import pickle
from dataclasses import dataclass

from src.exception import CustomException
from src.logger import logging
from src.constant import artifact_folder


@dataclass
class PredictionFileDetail:
    prediction_file_path: str
    prediction_file_name: str


class PredictionPipeline:
    def __init__(self):
        try:
            # Correct Paths
            self.model_path = os.path.join(artifact_folder, "model.pkl")
            self.preprocessor_path = os.path.join(artifact_folder, "feature_store", "preprocessor.pkl")

            logging.info("PredictionPipeline initialized.")

        except Exception as e:
            raise CustomException(e, sys)

    def run_pipeline(self, request):
        try:
            # ----------- 1. Load uploaded CSV ----------
            file = request.files['file']
            input_df = pd.read_csv(file)

            logging.info("Uploaded file loaded successfully.")
            logging.info(f"Input data:\n{input_df.head()}")

            # ----------- 2. Load Preprocessor ----------
            if not os.path.exists(self.preprocessor_path):
                raise FileNotFoundError(f"Preprocessor file not found at: {self.preprocessor_path}")

            with open(self.preprocessor_path, 'rb') as f:
                preprocessor = pickle.load(f)

            logging.info("Preprocessor loaded successfully.")

            # ----------- 3. Load Trained Model ----------
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Model file not found at: {self.model_path}")

            with open(self.model_path, 'rb') as f:
                model = pickle.load(f)

            logging.info("Trained model loaded successfully.")

            # ----------- 4. Transform Data ----------
            transformed_data = preprocessor.transform(input_df)

            # ----------- 5. Predict ----------
            predictions = model.predict(transformed_data)

            input_df['prediction'] = predictions

            # ----------- 6. Save Output ----------
            output_file_name = "predictions.csv"
            prediction_dir = os.path.join(artifact_folder, "prediction_output")
            os.makedirs(prediction_dir, exist_ok=True)

            output_file_path = os.path.join(prediction_dir, output_file_name)
            input_df.to_csv(output_file_path, index=False)

            logging.info(f"Predictions saved at: {output_file_path}")

            return PredictionFileDetail(
                prediction_file_path=output_file_path,
                prediction_file_name=output_file_name
            )

        except Exception as e:
            raise CustomException(e, sys)
