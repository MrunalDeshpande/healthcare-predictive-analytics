from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from models import Prediction, User
from utils.auth_middleware import token_required
from sqlalchemy import func
import json

analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/predictions', methods=['GET'])
@token_required
def get_predictions(current_user):
    """Get user's prediction history with search and filter options"""
    # Query parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    disease_type = request.args.get('disease_type', '')
    risk_level = request.args.get('risk_level', '')
    search = request.args.get('search', '')
    
    query = Prediction.query.filter_by(user_id=current_user.id)
    
    if disease_type:
        query = query.filter_by(disease_type=disease_type)
    if risk_level:
        query = query.filter_by(risk_level=risk_level)
    if search:
        query = query.filter(Prediction.patient_name.ilike(f'%{search}%'))
    
    query = query.order_by(Prediction.created_at.desc())
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'success': True,
        'predictions': [p.to_dict() for p in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': page,
        'per_page': per_page
    }), 200


@analytics_bp.route('/predictions/<int:pred_id>', methods=['DELETE'])
@token_required
def delete_prediction(current_user, pred_id):
    """Delete a specific prediction record"""
    pred = Prediction.query.filter_by(id=pred_id, user_id=current_user.id).first()
    
    if not pred:
        return jsonify({'success': False, 'message': 'Prediction not found'}), 404
    
    from database import db
    db.session.delete(pred)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Prediction deleted successfully'}), 200


@analytics_bp.route('/dashboard/stats', methods=['GET'])
@token_required
def get_dashboard_stats(current_user):
    """Get analytics statistics for the dashboard"""
    # Total predictions by this user
    total = Prediction.query.filter_by(user_id=current_user.id).count()
    high_risk = Prediction.query.filter_by(user_id=current_user.id, risk_level='High').count()
    medium_risk = Prediction.query.filter_by(user_id=current_user.id, risk_level='Medium').count()
    low_risk = Prediction.query.filter_by(user_id=current_user.id, risk_level='Low').count()
    diabetes_total = Prediction.query.filter_by(user_id=current_user.id, disease_type='diabetes').count()
    heart_total = Prediction.query.filter_by(user_id=current_user.id, disease_type='heart').count()
    
    # Recent predictions (last 5)
    recent = Prediction.query.filter_by(user_id=current_user.id)\
        .order_by(Prediction.created_at.desc()).limit(5).all()
    
    # Average confidence
    avg_confidence_result = Prediction.query.filter_by(user_id=current_user.id)\
        .with_entities(func.avg(Prediction.confidence)).scalar()
    avg_confidence = round(float(avg_confidence_result), 2) if avg_confidence_result else 0
    
    return jsonify({
        'success': True,
        'stats': {
            'total_predictions': total,
            'high_risk': high_risk,
            'medium_risk': medium_risk,
            'low_risk': low_risk,
            'diabetes_total': diabetes_total,
            'heart_total': heart_total,
            'avg_confidence': avg_confidence
        },
        'recent_predictions': [p.to_dict() for p in recent]
    }), 200


@analytics_bp.route('/dashboard/charts', methods=['GET'])
@token_required
def get_chart_data(current_user):
    """Get chart data for the analytics dashboard"""
    # Monthly predictions over last 6 months
    six_months_ago = datetime.utcnow() - timedelta(days=180)
    
    monthly_query = Prediction.query.filter(
        Prediction.user_id == current_user.id,
        Prediction.created_at >= six_months_ago
    ).all()
    
    # Group by month
    monthly_data = {}
    for pred in monthly_query:
        month_key = pred.created_at.strftime('%Y-%m')
        month_label = pred.created_at.strftime('%b %Y')
        if month_key not in monthly_data:
            monthly_data[month_key] = {'month': month_label, 'total': 0, 'high': 0, 'medium': 0, 'low': 0, 'diabetes': 0, 'heart': 0}
        monthly_data[month_key]['total'] += 1
        monthly_data[month_key][pred.risk_level.lower()] += 1
        monthly_data[month_key][pred.disease_type] += 1
    
    monthly_list = sorted(monthly_data.values(), key=lambda x: x['month'])
    
    # Risk distribution
    high_risk = Prediction.query.filter_by(user_id=current_user.id, risk_level='High').count()
    medium_risk = Prediction.query.filter_by(user_id=current_user.id, risk_level='Medium').count()
    low_risk = Prediction.query.filter_by(user_id=current_user.id, risk_level='Low').count()
    
    risk_distribution = [
        {'name': 'High Risk', 'value': high_risk, 'color': '#ef4444'},
        {'name': 'Medium Risk', 'value': medium_risk, 'color': '#f59e0b'},
        {'name': 'Low Risk', 'value': low_risk, 'color': '#10b981'}
    ]
    
    # Disease distribution
    diabetes_count = Prediction.query.filter_by(user_id=current_user.id, disease_type='diabetes').count()
    heart_count = Prediction.query.filter_by(user_id=current_user.id, disease_type='heart').count()
    
    disease_distribution = [
        {'name': 'Diabetes', 'value': diabetes_count, 'color': '#3b82f6'},
        {'name': 'Heart Disease', 'value': heart_count, 'color': '#ec4899'}
    ]
    
    return jsonify({
        'success': True,
        'monthly_trends': monthly_list,
        'risk_distribution': risk_distribution,
        'disease_distribution': disease_distribution
    }), 200


@analytics_bp.route('/ml/metadata', methods=['GET'])
@token_required
def get_ml_metadata(current_user):
    """Return ML model performance metadata"""
    import os
    metadata_path = os.path.join('ml_models', 'ml_metadata.json')
    if not os.path.exists(metadata_path):
        return jsonify({'success': False, 'message': 'Model metadata not found. Run ml/train.py first.'}), 404
    
    with open(metadata_path, 'r') as f:
        metadata = json.load(f)
    
    return jsonify({'success': True, 'metadata': metadata}), 200
