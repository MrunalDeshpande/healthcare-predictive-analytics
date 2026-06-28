"""
Health recommendations engine based on prediction inputs and risk levels.
"""

def get_diabetes_recommendations(input_data, risk_level, confidence):
    """Generate personalized diabetes recommendations based on input data and risk"""
    recommendations = []
    
    glucose = float(input_data.get('glucose', 0))
    bmi = float(input_data.get('bmi', 0))
    age = int(input_data.get('age', 0))
    blood_pressure = float(input_data.get('blood_pressure', 0))
    insulin = float(input_data.get('insulin', 0))
    
    # General recommendation by risk level
    if risk_level == 'High':
        recommendations.append({
            'category': 'Urgent Action',
            'icon': '🚨',
            'title': 'Immediate Medical Consultation Required',
            'description': 'Your risk profile indicates high likelihood of diabetes. Please consult a healthcare provider within the next 24-48 hours for proper diagnosis and treatment.'
        })
    elif risk_level == 'Medium':
        recommendations.append({
            'category': 'Medical Follow-up',
            'icon': '⚠️',
            'title': 'Schedule a Medical Check-up',
            'description': 'Your indicators show moderate diabetes risk. Schedule an appointment with your doctor within the next 2-4 weeks for glucose testing and evaluation.'
        })
    else:
        recommendations.append({
            'category': 'Preventive Care',
            'icon': '✅',
            'title': 'Maintain Healthy Habits',
            'description': 'Your risk is currently low. Continue maintaining healthy lifestyle habits and schedule annual check-ups to stay on track.'
        })
    
    # Glucose-based recommendations
    if glucose > 140:
        recommendations.append({
            'category': 'Diet',
            'icon': '🥗',
            'title': 'Reduce Sugar and Refined Carbohydrate Intake',
            'description': f'Your glucose level ({glucose} mg/dL) is elevated. Avoid sugary beverages, white bread, pastries, and processed foods. Opt for whole grains, vegetables, and lean proteins.'
        })
    elif glucose > 100:
        recommendations.append({
            'category': 'Diet',
            'icon': '🥗',
            'title': 'Monitor Blood Sugar Intake',
            'description': f'Your glucose level ({glucose} mg/dL) is slightly above normal. Consider reducing intake of high-glycemic foods and increasing fiber-rich vegetables.'
        })
    
    # BMI-based recommendations
    if bmi >= 30:
        recommendations.append({
            'category': 'Weight Management',
            'icon': '⚖️',
            'title': 'Weight Loss Program Recommended',
            'description': f'Your BMI ({bmi:.1f}) indicates obesity. A 5-10% reduction in body weight can significantly reduce diabetes risk. Consider working with a nutritionist and exercise specialist.'
        })
    elif bmi >= 25:
        recommendations.append({
            'category': 'Weight Management',
            'icon': '⚖️',
            'title': 'Manage Body Weight',
            'description': f'Your BMI ({bmi:.1f}) is in the overweight range. Aim for a healthy BMI between 18.5 and 24.9 through balanced diet and regular exercise.'
        })
    
    # Blood pressure recommendations
    if blood_pressure > 90:
        recommendations.append({
            'category': 'Cardiovascular',
            'icon': '❤️',
            'title': 'Monitor Blood Pressure',
            'description': f'Your blood pressure reading ({blood_pressure} mmHg) may be elevated. Reduce sodium intake, practice relaxation techniques, and monitor BP regularly.'
        })
    
    # Exercise recommendation
    recommendations.append({
        'category': 'Physical Activity',
        'icon': '🏃',
        'title': 'Regular Physical Activity',
        'description': 'Aim for at least 150 minutes of moderate aerobic exercise per week (e.g., brisk walking, swimming, cycling). Physical activity improves insulin sensitivity by up to 40%.'
    })
    
    # Age-based recommendation
    if age >= 45:
        recommendations.append({
            'category': 'Screening',
            'icon': '🔬',
            'title': 'Annual Diabetes Screening',
            'description': 'Adults 45 and older should get a fasting blood glucose test annually. Early detection and treatment can prevent or delay complications.'
        })
    
    # Insulin recommendation
    if insulin == 0 or insulin < 16:
        recommendations.append({
            'category': 'Lab Tests',
            'icon': '💉',
            'title': 'Fasting Insulin Test',
            'description': 'Consider getting a fasting insulin test to assess insulin resistance. Low fasting insulin with high glucose can indicate type 1 or LADA diabetes.'
        })
    
    return recommendations


def get_heart_recommendations(input_data, risk_level, confidence):
    """Generate personalized heart disease recommendations based on input data and risk"""
    recommendations = []
    
    age = int(input_data.get('age', 0))
    sex = int(input_data.get('sex', 0))
    chol = float(input_data.get('chol', 0))
    trestbps = float(input_data.get('trestbps', 0))
    thalach = float(input_data.get('thalach', 0))
    cp = int(input_data.get('cp', 0))
    exang = int(input_data.get('exang', 0))
    oldpeak = float(input_data.get('oldpeak', 0))
    fbs = int(input_data.get('fbs', 0))
    
    # General recommendation by risk level
    if risk_level == 'High':
        recommendations.append({
            'category': 'Urgent Action',
            'icon': '🚨',
            'title': 'Immediate Cardiology Consultation',
            'description': 'Your profile indicates high risk of heart disease. Seek immediate evaluation from a cardiologist. If you experience chest pain, shortness of breath, or dizziness, call emergency services.'
        })
    elif risk_level == 'Medium':
        recommendations.append({
            'category': 'Medical Follow-up',
            'icon': '⚠️',
            'title': 'Cardiology Evaluation Recommended',
            'description': 'Your indicators suggest moderate heart disease risk. Schedule a comprehensive cardiovascular evaluation including ECG, echocardiogram, and stress test within 2-4 weeks.'
        })
    else:
        recommendations.append({
            'category': 'Preventive Care',
            'icon': '✅',
            'title': 'Heart-Healthy Lifestyle',
            'description': 'Your current risk is low. Continue heart-healthy habits including regular exercise, balanced diet, no smoking, and annual check-ups.'
        })
    
    # Cholesterol recommendations
    if chol > 240:
        recommendations.append({
            'category': 'Diet',
            'icon': '🥗',
            'title': 'Reduce Cholesterol Intake',
            'description': f'Your cholesterol ({chol} mg/dL) is high. Avoid saturated fats, trans fats, and dietary cholesterol. Increase intake of omega-3 fatty acids (salmon, walnuts) and soluble fiber (oats, legumes).'
        })
    elif chol > 200:
        recommendations.append({
            'category': 'Diet',
            'icon': '🥗',
            'title': 'Monitor Cholesterol Levels',
            'description': f'Your cholesterol ({chol} mg/dL) is borderline high. Limit red meat, full-fat dairy, and fried foods. Get a lipid panel test every 6 months.'
        })
    
    # Blood pressure
    if trestbps > 140:
        recommendations.append({
            'category': 'Blood Pressure',
            'icon': '📊',
            'title': 'Hypertension Management',
            'description': f'Your resting BP ({trestbps} mmHg) is high. Follow the DASH diet, reduce sodium to under 2.3g/day, limit alcohol, and take prescribed medications consistently.'
        })
    
    # Chest pain type
    if cp in [3, 4]:
        recommendations.append({
            'category': 'Symptoms',
            'icon': '💔',
            'title': 'Chest Pain Evaluation',
            'description': 'You reported atypical or non-anginal chest pain. Please discuss these symptoms with your cardiologist. Keep a symptom diary noting when episodes occur, duration, and triggers.'
        })
    
    # Exercise-induced angina
    if exang == 1:
        recommendations.append({
            'category': 'Exercise',
            'icon': '🏋️',
            'title': 'Supervised Exercise Program',
            'description': 'Exercise-induced angina suggests coronary artery disease. Work with a cardiac rehabilitation specialist to create a safe, supervised exercise program.'
        })
    
    # ST depression
    if oldpeak > 2:
        recommendations.append({
            'category': 'ECG',
            'icon': '📈',
            'title': 'Stress ECG Follow-up',
            'description': f'Your ST depression ({oldpeak} mm) during exercise suggests possible ischemia. Your doctor may recommend a nuclear stress test or coronary angiography.'
        })
    
    # Fasting blood sugar
    if fbs == 1:
        recommendations.append({
            'category': 'Metabolic',
            'icon': '🩸',
            'title': 'Diabetes-Heart Disease Connection',
            'description': 'High fasting blood sugar significantly increases cardiovascular risk. Work with your doctor to control blood sugar through medication, diet, and exercise.'
        })
    
    # Exercise recommendation
    recommendations.append({
        'category': 'Physical Activity',
        'icon': '🚴',
        'title': 'Cardiovascular Exercise',
        'description': 'Engage in at least 30 minutes of moderate-intensity aerobic exercise, 5 days a week. Activities like brisk walking, cycling, and swimming strengthen the heart muscle.'
    })
    
    # Smoking
    recommendations.append({
        'category': 'Lifestyle',
        'icon': '🚭',
        'title': 'Avoid Tobacco Products',
        'description': 'If you smoke, quitting is the single most important thing you can do for your heart health. Smoking doubles the risk of heart disease. Seek smoking cessation support.'
    })
    
    return recommendations
