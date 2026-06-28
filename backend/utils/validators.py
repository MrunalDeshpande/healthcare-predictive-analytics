import re


def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password(password):
    """Validate password strength (min 8 chars, at least 1 letter and 1 number)"""
    if len(password) < 8:
        return False, 'Password must be at least 8 characters long'
    if not re.search(r'[A-Za-z]', password):
        return False, 'Password must contain at least one letter'
    if not re.search(r'\d', password):
        return False, 'Password must contain at least one number'
    return True, 'Valid'


def validate_diabetes_input(data):
    """Validate diabetes prediction input fields"""
    required_fields = ['pregnancies', 'glucose', 'blood_pressure', 'skin_thickness',
                       'insulin', 'bmi', 'diabetes_pedigree', 'age']
    errors = []
    
    for field in required_fields:
        if field not in data:
            errors.append(f'Missing field: {field}')
    
    if errors:
        return False, errors
    
    # Range validations
    try:
        if not (0 <= int(data['pregnancies']) <= 20):
            errors.append('Pregnancies must be between 0 and 20')
        if not (40 <= float(data['glucose']) <= 300):
            errors.append('Glucose must be between 40 and 300 mg/dL')
        if not (20 <= float(data['blood_pressure']) <= 200):
            errors.append('Blood pressure must be between 20 and 200 mmHg')
        if not (0 <= float(data['skin_thickness']) <= 100):
            errors.append('Skin thickness must be between 0 and 100 mm')
        if not (0 <= float(data['insulin']) <= 1000):
            errors.append('Insulin must be between 0 and 1000 μU/mL')
        if not (10 <= float(data['bmi']) <= 70):
            errors.append('BMI must be between 10 and 70')
        if not (0 <= float(data['diabetes_pedigree']) <= 3):
            errors.append('Diabetes pedigree function must be between 0 and 3')
        if not (18 <= int(data['age']) <= 120):
            errors.append('Age must be between 18 and 120')
    except (ValueError, TypeError) as e:
        errors.append(f'Invalid data type: {str(e)}')
    
    return len(errors) == 0, errors


def validate_heart_input(data):
    """Validate heart disease prediction input fields"""
    required_fields = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg',
                       'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal']
    errors = []
    
    for field in required_fields:
        if field not in data:
            errors.append(f'Missing field: {field}')
    
    if errors:
        return False, errors
    
    try:
        if not (18 <= int(data['age']) <= 120):
            errors.append('Age must be between 18 and 120')
        if int(data['sex']) not in [0, 1]:
            errors.append('Sex must be 0 (Female) or 1 (Male)')
        if int(data['cp']) not in [1, 2, 3, 4]:
            errors.append('Chest pain type must be 1, 2, 3, or 4')
        if not (80 <= float(data['trestbps']) <= 250):
            errors.append('Resting blood pressure must be between 80 and 250 mmHg')
        if not (100 <= float(data['chol']) <= 600):
            errors.append('Cholesterol must be between 100 and 600 mg/dL')
        if int(data['fbs']) not in [0, 1]:
            errors.append('Fasting blood sugar must be 0 or 1')
        if int(data['restecg']) not in [0, 1, 2]:
            errors.append('Resting ECG must be 0, 1, or 2')
        if not (70 <= float(data['thalach']) <= 220):
            errors.append('Max heart rate must be between 70 and 220 bpm')
        if int(data['exang']) not in [0, 1]:
            errors.append('Exercise-induced angina must be 0 or 1')
        if not (0 <= float(data['oldpeak']) <= 7):
            errors.append('ST depression must be between 0 and 7')
        if int(data['slope']) not in [1, 2, 3]:
            errors.append('Slope must be 1, 2, or 3')
        if not (0 <= int(data['ca']) <= 3):
            errors.append('Number of vessels must be between 0 and 3')
        if int(data['thal']) not in [3, 6, 7]:
            errors.append('Thal must be 3, 6, or 7')
    except (ValueError, TypeError) as e:
        errors.append(f'Invalid data type: {str(e)}')
    
    return len(errors) == 0, errors
