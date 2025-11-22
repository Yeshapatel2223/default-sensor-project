import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import pickle
import os

# Load CSV
df = pd.read_csv(r"C:\Users\yesha\OneDrive\Desktop\YourProject\prediction_Artifacts\wafer_test_sample.csv")

# Features & target
X = df[[f"sensor{i}" for i in range(1,60)]]
y = df['good/bad']

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
model = RandomForestClassifier()
model.fit(X_train, y_train)

# Save model
os.makedirs("prediction_Artifacts", exist_ok=True)
with open(r"prediction_Artifacts/wafer_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Wafer model trained and saved!")
