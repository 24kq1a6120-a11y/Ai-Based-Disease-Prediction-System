import numpy as np
import joblib
import os

from .model_trainer import DiseaseModelTrainer


class DiseasePredictor:
    def __init__(self):
        self.model = None
        self.label_encoder = None
        self.feature_columns = None
        self.accuracy = None

        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(BASE_DIR, "disease_model.pkl")

        self.load_model(model_path)

    def _set_model_data(self, model_data):
        if not isinstance(model_data, dict):
            raise ValueError("Invalid model payload")

        self.model = model_data['model']
        self.label_encoder = model_data['label_encoder']
        self.feature_columns = model_data['feature_columns']
        self.accuracy = model_data.get('accuracy', 0.0)
        print(f"Model loaded successfully! Accuracy: {self.accuracy:.4f}")

    def load_model(self, model_path):
        """Load the trained model or train a new one if the file is missing/corrupt."""

        if os.path.exists(model_path):
            try:
                model_data = joblib.load(model_path)
                self._set_model_data(model_data)
                return
            except Exception as exc:
                print(f"Could not load model from {model_path}: {exc}")

        print(f"Training a new model because {model_path} is missing or invalid")

        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        PROJECT_ROOT = os.path.dirname(os.path.dirname(BASE_DIR))

        dataset_path = os.path.join(
            PROJECT_ROOT,
            "dataset",
            "disease_symptoms.csv"
        )

        trainer = DiseaseModelTrainer()
        trainer.train_model(dataset_path, model_path)

        model_data = joblib.load(model_path)
        self._set_model_data(model_data)

    def predict(self, symptoms_dict):
        if self.model is None:
            raise ValueError("Model not loaded!")

        feature_vector = np.zeros(len(self.feature_columns))

        for i, feature in enumerate(self.feature_columns):
            if feature in symptoms_dict:
                feature_vector[i] = float(symptoms_dict[feature])

        feature_vector = feature_vector.reshape(1, -1)

        probabilities = self.model.predict_proba(feature_vector)[0]
        predicted_class_idx = np.argmax(probabilities)
        confidence = probabilities[predicted_class_idx]

        disease = self.label_encoder.inverse_transform([predicted_class_idx])[0]

        risk_level = self.get_risk_level(confidence)

        return {
            'disease': disease,
            'confidence': float(confidence),
            'risk_level': risk_level,
            'all_probabilities': {
                disease: float(prob)
                for disease, prob in zip(
                    self.label_encoder.classes_,
                    probabilities
                )
            }
        }

    def get_risk_level(self, confidence):
        if confidence >= 0.8:
            return "High"
        elif confidence >= 0.5:
            return "Medium"
        return "Low"

    def get_disease_info(self, disease_name):
        disease_info = {
            "COVID-19": {
                "description": "A respiratory illness caused by the SARS-CoV-2 virus.",
                "symptoms": ["fever", "cough", "fatigue", "sore throat", "shortness of breath"]
            },
            "Diabetes": {
                "description": "A metabolic disorder affecting blood sugar regulation.",
                "symptoms": ["weight loss", "appetite loss", "fatigue"]
            },
            "Hypertension": {
                "description": "A condition in which the force of blood against artery walls is too high.",
                "symptoms": ["headache", "dizziness", "chest pain"]
            },
            "Asthma": {
                "description": "A chronic condition that narrows and inflames the airways.",
                "symptoms": ["cough", "shortness of breath", "chest pain"]
            },
            "Migraine": {
                "description": "A neurological condition causing recurring headaches.",
                "symptoms": ["headache", "dizziness", "blurred vision"]
            },
            "Arthritis": {
                "description": "Inflammation of one or more joints causing pain and stiffness.",
                "symptoms": ["joint pain", "muscle pain", "fatigue"]
            },
            "Pneumonia": {
                "description": "An infection that inflames the air sacs in one or both lungs.",
                "symptoms": ["fever", "cough", "chest pain", "shortness of breath"]
            },
            "Malaria": {
                "description": "A mosquito-borne disease caused by Plasmodium parasites.",
                "symptoms": ["fever", "fatigue", "headache", "vomiting"]
            },
            "Typhoid": {
                "description": "A bacterial infection that can spread through contaminated food and water.",
                "symptoms": ["fever", "headache", "diarrhea", "fatigue"]
            },
            "Dengue": {
                "description": "A viral infection transmitted by mosquitoes.",
                "symptoms": ["fever", "rash", "joint pain", "muscle pain"]
            }
        }

        return disease_info.get(disease_name, {
            "description": "Additional medical evaluation is recommended.",
            "symptoms": []
        })

    def generate_recommendations(self, disease_name, risk_level):
        recommendations = []
        if risk_level == "High":
            recommendations.append("Seek medical attention promptly and avoid self-diagnosis.")
        elif risk_level == "Medium":
            recommendations.append("Schedule a consultation with a healthcare professional soon.")
        else:
            recommendations.append("Monitor symptoms and rest while keeping hydrated.")

        if disease_name in {"COVID-19", "Pneumonia", "Asthma"}:
            recommendations.append("Avoid exposure to smoke, pollutants, and crowded indoor spaces.")
        elif disease_name in {"Dengue", "Malaria"}:
            recommendations.append("Use mosquito protection and seek care if the fever worsens.")
        elif disease_name == "Diabetes":
            recommendations.append("Maintain hydration and follow your regular care plan.")

        return recommendations


predictor = DiseasePredictor()