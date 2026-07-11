import os
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder


class DiseaseModelTrainer:
    def __init__(self):
        self.symptoms = [
            "fever",
            "cough",
            "headache",
            "fatigue",
            "nausea",
            "vomiting",
            "diarrhea",
            "rash",
            "joint_pain",
            "muscle_pain",
            "sore_throat",
            "shortness_of_breath",
            "chest_pain",
            "dizziness",
            "vision_blurred",
            "weight_loss",
            "appetite_loss",
            "sleep_disturbance"
        ]

        self.disease_patterns = {
            "COVID-19": ["fever", "cough", "fatigue", "sore_throat", "shortness_of_breath"],
            "Diabetes": ["weight_loss", "appetite_loss", "fatigue"],
            "Hypertension": ["headache", "dizziness", "chest_pain"],
            "Asthma": ["cough", "shortness_of_breath", "chest_pain"],
            "Migraine": ["headache", "dizziness", "vision_blurred"],
            "Arthritis": ["joint_pain", "muscle_pain", "fatigue"],
            "Pneumonia": ["fever", "cough", "chest_pain", "shortness_of_breath"],
            "Malaria": ["fever", "fatigue", "headache", "vomiting"],
            "Typhoid": ["fever", "headache", "diarrhea", "fatigue"],
            "Dengue": ["fever", "rash", "joint_pain", "muscle_pain"]
        }

    def create_model(self):
        print("=" * 60)
        print("🤖 AI DISEASE PREDICTION MODEL")
        print("=" * 60)

        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_dir = os.path.join(project_root, "model")
        dataset_dir = os.path.join(project_root, "dataset")
        os.makedirs(model_dir, exist_ok=True)
        os.makedirs(dataset_dir, exist_ok=True)

        data = []
        labels = []

        np.random.seed(42)
        print("Creating dataset...")

        for disease, disease_symptoms in self.disease_patterns.items():
            for _ in range(100):
                row = np.zeros(len(self.symptoms), dtype=int)

                for symptom in disease_symptoms:
                    idx = self.symptoms.index(symptom)
                    row[idx] = np.random.choice([0, 1], p=[0.15, 0.85])

                for j in range(len(self.symptoms)):
                    if row[j] == 0:
                        row[j] = np.random.choice([0, 1], p=[0.92, 0.08])

                data.append(row)
                labels.append(disease)

        X = pd.DataFrame(data, columns=self.symptoms)
        y = pd.Series(labels)

        dataset = X.copy()
        dataset["disease"] = y
        dataset_path = os.path.join(dataset_dir, "disease_symptoms.csv")
        dataset.to_csv(dataset_path, index=False)

        print("Dataset created :", len(dataset))

        label_encoder = LabelEncoder()
        y_encoded = label_encoder.fit_transform(y)

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y_encoded,
            test_size=0.2,
            random_state=42,
            stratify=y_encoded
        )

        print("\nTraining Random Forest Model...")
        model = RandomForestClassifier(n_estimators=200, max_depth=12, random_state=42)
        model.fit(X_train, y_train)

        accuracy = model.score(X_test, y_test)
        print(f"Accuracy : {accuracy:.4f}")

        model_data = {
            "model": model,
            "label_encoder": label_encoder,
            "feature_columns": self.symptoms,
            "accuracy": accuracy
        }

        model_path = os.path.join(model_dir, "disease_model.pkl")
        joblib.dump(model_data, model_path)

        print("\nModel saved successfully!")
        print(f"Location : {model_path}")
        return model_data

    def train_model(self, dataset_path, model_path):
        if os.path.exists(dataset_path):
            df = pd.read_csv(dataset_path)
            X = df.drop(columns=["disease"])
            y = df["disease"]
        else:
            X, y = self._build_synthetic_dataset()

        label_encoder = LabelEncoder()
        y_encoded = label_encoder.fit_transform(y)

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y_encoded,
            test_size=0.2,
            random_state=42,
            stratify=y_encoded
        )

        model = RandomForestClassifier(n_estimators=200, max_depth=12, random_state=42)
        model.fit(X_train, y_train)
        accuracy = model.score(X_test, y_test)

        model_data = {
            "model": model,
            "label_encoder": label_encoder,
            "feature_columns": list(X.columns),
            "accuracy": accuracy
        }

        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        joblib.dump(model_data, model_path)
        return model_data

    def _build_synthetic_dataset(self):
        data = []
        labels = []
        np.random.seed(42)

        for disease, disease_symptoms in self.disease_patterns.items():
            for _ in range(100):
                row = np.zeros(len(self.symptoms), dtype=int)
                for symptom in disease_symptoms:
                    idx = self.symptoms.index(symptom)
                    row[idx] = np.random.choice([0, 1], p=[0.15, 0.85])

                for j in range(len(self.symptoms)):
                    if row[j] == 0:
                        row[j] = np.random.choice([0, 1], p=[0.92, 0.08])

                data.append(row)
                labels.append(disease)

        X = pd.DataFrame(data, columns=self.symptoms)
        y = pd.Series(labels)
        return X, y


if __name__ == "__main__":
    DiseaseModelTrainer().create_model()