from flask import Blueprint, request, jsonify
from datetime import datetime
import pickle
import numpy as np
import json
import os
from config import Config
from database import db
from models import Prediction
from utils.auth_middleware import token_required
from utils.validators import validate_diabetes_input, validate_heart_input
from utils.recommendations import get_diabetes_recommendations, get_heart_recommendations

predict_bp = Blueprint('predict', __name__)

# Cache loaded models in memory to avoid reloading on every request
_models_cache = {}


def load_model(disease_type):
    """Load the ML model and scaler for a given disease type"""
    if disease_type in _models_cache:
        return _models_cache[disease_type]
    
    model_path = os.path.join(Config.ML_MODELS_DIR, f'{disease_type}_model.pkl')
    scaler_path = os.path.join(Config.ML_MODELS_DIR, f'{disease_type}_scaler.pkl')
    metadata_path = os.path.join(Config.ML_MODELS_DIR, 'ml_metadata.json')
    
    if not os.path.exists(model_path):
        raise FileNotFoundError(f'Model file not found: {model_path}. Please run ml/train.py first.')
    
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    with open(scaler_path, 'rb') as f:
        scaler = pickle.load(f)
    
    metadata = {}
    if os.path.exists(metadata_path):
        with open(metadata_path, 'r') as f:
            all_metadata = json.load(f)
            metadata = all_metadata.get(disease_type, {})
    
    _models_cache[disease_type] = (model, scaler, metadata)
    return model, scaler, metadata


def get_risk_level(confidence):
    """Classify confidence score into Low/Medium/High risk"""
    if confidence >= 70:
        return 'High'
    elif confidence >= 40:
        return 'Medium'
    else:
        return 'Low'


@predict_bp.route('/diabetes', methods=['POST'])
@token_required
def predict_diabetes(current_user):
    """Predict diabetes risk from patient inputs"""
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'message': 'No data provided'}), 400
    
    # Validate input
    valid, errors = validate_diabetes_input(data)
    if not valid:
        return jsonify({'success': False, 'message': 'Validation failed', 'errors': errors}), 400
    
    try:
        model, scaler, metadata = load_model('diabetes')
    except FileNotFoundError as e:
        return jsonify({'success': False, 'message': str(e)}), 503
    
    # Prepare features in training order
    features = np.array([[
        float(data['pregnancies']),
        float(data['glucose']),
        float(data['blood_pressure']),
        float(data['skin_thickness']),
        float(data['insulin']),
        float(data['bmi']),
        float(data['diabetes_pedigree']),
        float(data['age'])
    ]])
    
    # Scale features
    features_scaled = scaler.transform(features)
    
    # Get prediction and probability
    prediction = int(model.predict(features_scaled)[0])
    probabilities = model.predict_proba(features_scaled)[0]
    confidence = round(float(probabilities[prediction]) * 100, 2)
    
    # If predicted 0 (no diabetes), risk is based on probability of class 1 (diabetes)
    risk_confidence = round(float(probabilities[1]) * 100, 2)
    risk_level = get_risk_level(risk_confidence)
    
    # Get feature importance from metadata
    feature_importance = metadata.get('feature_importance', {})
    model_name = metadata.get('best_model', 'Unknown')
    
    # Generate recommendations
    input_display = {
        'pregnancies': data['pregnancies'],
        'glucose': data['glucose'],
        'blood_pressure': data['blood_pressure'],
        'skin_thickness': data['skin_thickness'],
        'insulin': data['insulin'],
        'bmi': data['bmi'],
        'diabetes_pedigree': data['diabetes_pedigree'],
        'age': data['age']
    }
    recommendations = get_diabetes_recommendations(input_display, risk_level, risk_confidence)
    
    # Save prediction to database
    pred_record = Prediction(
        user_id=current_user.id,
        disease_type='diabetes',
        patient_name=data.get('patient_name', current_user.full_name or current_user.username),
        input_data=json.dumps(input_display),
        risk_level=risk_level,
        confidence=risk_confidence,
        prediction_value=prediction,
        model_used=model_name,
        recommendations=json.dumps(recommendations),
        feature_importance=json.dumps(feature_importance)
    )
    db.session.add(pred_record)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'prediction': prediction,
        'risk_level': risk_level,
        'confidence': risk_confidence,
        'model_used': model_name,
        'feature_importance': feature_importance,
        'recommendations': recommendations,
        'prediction_id': pred_record.id,
        'model_accuracies': metadata.get('model_accuracies', {})
    }), 200


@predict_bp.route('/heart', methods=['POST'])
@token_required
def predict_heart(current_user):
    """Predict heart disease risk from patient inputs"""
    data = request.get_json()
    
    if not data:
        return jsonify({'success': False, 'message': 'No data provided'}), 400
    
    # Validate input
    valid, errors = validate_heart_input(data)
    if not valid:
        return jsonify({'success': False, 'message': 'Validation failed', 'errors': errors}), 400
    
    try:
        model, scaler, metadata = load_model('heart')
    except FileNotFoundError as e:
        return jsonify({'success': False, 'message': str(e)}), 503
    
    # Prepare features in training order
    features = np.array([[
        float(data['age']),
        float(data['sex']),
        float(data['cp']),
        float(data['trestbps']),
        float(data['chol']),
        float(data['fbs']),
        float(data['restecg']),
        float(data['thalach']),
        float(data['exang']),
        float(data['oldpeak']),
        float(data['slope']),
        float(data['ca']),
        float(data['thal'])
    ]])
    
    # Scale features
    features_scaled = scaler.transform(features)
    
    # Get prediction and probability
    prediction = int(model.predict(features_scaled)[0])
    probabilities = model.predict_proba(features_scaled)[0]
    
    risk_confidence = round(float(probabilities[1]) * 100, 2)
    risk_level = get_risk_level(risk_confidence)
    
    # Get metadata
    feature_importance = metadata.get('feature_importance', {})
    model_name = metadata.get('best_model', 'Unknown')
    
    # Generate recommendations
    input_display = {
        'age': data['age'], 'sex': data['sex'], 'cp': data['cp'],
        'trestbps': data['trestbps'], 'chol': data['chol'], 'fbs': data['fbs'],
        'restecg': data['restecg'], 'thalach': data['thalach'], 'exang': data['exang'],
        'oldpeak': data['oldpeak'], 'slope': data['slope'], 'ca': data['ca'], 'thal': data['thal']
    }
    recommendations = get_heart_recommendations(input_display, risk_level, risk_confidence)
    
    # Save prediction to database
    pred_record = Prediction(
        user_id=current_user.id,
        disease_type='heart',
        patient_name=data.get('patient_name', current_user.full_name or current_user.username),
        input_data=json.dumps(input_display),
        risk_level=risk_level,
        confidence=risk_confidence,
        prediction_value=prediction,
        model_used=model_name,
        recommendations=json.dumps(recommendations),
        feature_importance=json.dumps(feature_importance)
    )
    db.session.add(pred_record)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'prediction': prediction,
        'risk_level': risk_level,
        'confidence': risk_confidence,
        'model_used': model_name,
        'feature_importance': feature_importance,
        'recommendations': recommendations,
        'prediction_id': pred_record.id,
        'model_accuracies': metadata.get('model_accuracies', {})
    }), 200
