from database import db
from datetime import datetime
import json


class User(db.Model):
    """User model for authentication and profile management"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(150), nullable=True)
    age = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.String(20), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    theme = db.Column(db.String(10), default='light')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    # Relationship
    predictions = db.relationship('Prediction', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'age': self.age,
            'gender': self.gender,
            'phone': self.phone,
            'theme': self.theme,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
        }


class Prediction(db.Model):
    """Model for storing prediction history"""
    __tablename__ = 'predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    disease_type = db.Column(db.String(50), nullable=False)  # 'diabetes' or 'heart'
    patient_name = db.Column(db.String(150), nullable=True)
    input_data = db.Column(db.Text, nullable=False)  # JSON string
    risk_level = db.Column(db.String(20), nullable=False)  # Low, Medium, High
    confidence = db.Column(db.Float, nullable=False)  # 0-100
    prediction_value = db.Column(db.Integer, nullable=False)  # 0 or 1
    model_used = db.Column(db.String(50), nullable=False)
    recommendations = db.Column(db.Text, nullable=True)  # JSON string
    feature_importance = db.Column(db.Text, nullable=True)  # JSON string
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'disease_type': self.disease_type,
            'patient_name': self.patient_name,
            'input_data': json.loads(self.input_data) if self.input_data else {},
            'risk_level': self.risk_level,
            'confidence': self.confidence,
            'prediction_value': self.prediction_value,
            'model_used': self.model_used,
            'recommendations': json.loads(self.recommendations) if self.recommendations else [],
            'feature_importance': json.loads(self.feature_importance) if self.feature_importance else {},
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
