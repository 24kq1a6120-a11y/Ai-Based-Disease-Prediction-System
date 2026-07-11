from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    predictions = db.relationship('Prediction', backref='user', lazy=True)

class Prediction(db.Model):
    __tablename__ = 'predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    symptoms = db.Column(db.Text)
    predicted_disease = db.Column(db.String(100))
    confidence_score = db.Column(db.Float)
    risk_level = db.Column(db.String(20))
    recommendations = db.Column(db.Text)
    prediction_date = db.Column(db.DateTime, default=datetime.utcnow)

class DiseaseInfo(db.Model):
    __tablename__ = 'disease_info'
    
    id = db.Column(db.Integer, primary_key=True)
    disease_name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    symptoms = db.Column(db.Text)
    precautions = db.Column(db.Text)
    medications = db.Column(db.Text)
    specialist = db.Column(db.String(100))