from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from database.db import db, User, Prediction, DiseaseInfo
from model.disease_model import predictor
from datetime import datetime
import os
import re

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(PROJECT_ROOT, 'frontend')

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///disease_prediction.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app, origins=['http://127.0.0.1:5500', 'http://localhost:5500'])
bcrypt = Bcrypt(app)
db.init_app(app)

# Create tables
with app.app_context():
    db.create_all()

@app.route('/', methods=['GET'])
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:filename>')
def serve_frontend(filename):
    full_path = os.path.join(FRONTEND_DIR, filename)

    if os.path.isdir(full_path):
        index_path = os.path.join(full_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(full_path, 'index.html')
        return jsonify({'error': 'Directory listing not allowed'}), 404

    if os.path.exists(full_path):
        return send_from_directory(FRONTEND_DIR, filename)

    return jsonify({'error': 'File not found'}), 404

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.json
        
        # Validate input
        required_fields = ['username', 'email', 'password']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate email
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', data['email']):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Check if user exists
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Hash password
        password_hash = bcrypt.generate_password_hash(data['password']).decode('utf-8')
        
        # Create user
        user = User(
            username=data['username'],
            email=data['email'],
            password_hash=password_hash,
            full_name=data.get('full_name'),
            age=data.get('age'),
            gender=data.get('gender')
        )
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': 'User registered successfully',
            'user_id': user.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.json
        
        if not data.get('username') or not data.get('password'):
            return jsonify({'error': 'Username and password required'}), 400
        
        user = User.query.filter_by(username=data['username']).first()
        
        if not user or not bcrypt.check_password_hash(user.password_hash, data['password']):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Create session
        session['user_id'] = user.id
        
        return jsonify({
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'full_name': user.full_name
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({'message': 'Logged out successfully'}), 200

@app.route('/api/predict', methods=['POST'])
def predict_disease():
    try:
        data = request.json
        user_id = session.get('user_id')
        
        if not data.get('symptoms'):
            return jsonify({'error': 'Symptoms data required'}), 400
        
        # Get prediction
        prediction_result = predictor.predict(data['symptoms'])
        
        # Get disease information
        disease_info = predictor.get_disease_info(prediction_result['disease'])
        
        # Generate recommendations
        recommendations = predictor.generate_recommendations(
            prediction_result['disease'],
            prediction_result['risk_level']
        )
        
        # Save prediction to database if user is logged in
        if user_id:
            prediction = Prediction(
                user_id=user_id,
                symptoms=str(data['symptoms']),
                predicted_disease=prediction_result['disease'],
                confidence_score=prediction_result['confidence'],
                risk_level=prediction_result['risk_level'],
                recommendations=' | '.join(recommendations)
            )
            db.session.add(prediction)
            db.session.commit()
        
        return jsonify({
            'prediction': prediction_result,
            'disease_info': disease_info,
            'recommendations': recommendations
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/predictions', methods=['GET'])
def get_predictions():
    try:
        user_id = session.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'User not authenticated'}), 401
        
        predictions = Prediction.query.filter_by(user_id=user_id).order_by(
            Prediction.prediction_date.desc()
        ).all()
        
        result = []
        for pred in predictions:
            result.append({
                'id': pred.id,
                'symptoms': pred.symptoms,
                'disease': pred.predicted_disease,
                'confidence': pred.confidence_score,
                'risk_level': pred.risk_level,
                'recommendations': pred.recommendations,
                'date': pred.prediction_date.strftime('%Y-%m-%d %H:%M')
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/user/profile', methods=['GET'])
def get_user_profile():
    try:
        user_id = session.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'User not authenticated'}), 401
        
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'full_name': user.full_name,
            'age': user.age,
            'gender': user.gender,
            'created_at': user.created_at.strftime('%Y-%m-%d %H:%M')
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'AI Disease Prediction System is running'}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)