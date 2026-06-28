import os
import urllib.request
import json
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score

# Ensure directories exist
os.makedirs("C:/Users/mruna/.gemini/antigravity/scratch/healthcare-predictive-analytics/ml/data", exist_ok=True)
os.makedirs("C:/Users/mruna/.gemini/antigravity/scratch/healthcare-predictive-analytics/backend/ml_models", exist_ok=True)

# Datasets URLs
DIABETES_URL = "https://raw.githubusercontent.com/plotly/datasets/master/diabetes.csv"
HEART_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data"

# Paths to local data files
DIABETES_PATH = "C:/Users/mruna/.gemini/antigravity/scratch/healthcare-predictive-analytics/ml/data/diabetes.csv"
HEART_PATH = "C:/Users/mruna/.gemini/antigravity/scratch/healthcare-predictive-analytics/ml/data/heart_cleveland.csv"

# Output paths
BACKEND_ML_DIR = "C:/Users/mruna/.gemini/antigravity/scratch/healthcare-predictive-analytics/backend/ml_models"

def download_data():
    print("Downloading Diabetes dataset...")
    try:
        urllib.request.urlretrieve(DIABETES_URL, DIABETES_PATH)
        print("Diabetes dataset downloaded successfully.")
    except Exception as e:
        print(f"Error downloading diabetes dataset: {e}")
        # Generate synthetic data if download fails
        generate_synthetic_diabetes()

    print("Downloading Heart Disease dataset...")
    try:
        urllib.request.urlretrieve(HEART_URL, HEART_PATH)
        print("Heart disease dataset downloaded successfully.")
    except Exception as e:
        print(f"Error downloading heart disease dataset: {e}")
        # Generate synthetic data if download fails
        generate_synthetic_heart()

def generate_synthetic_diabetes():
    print("Generating synthetic diabetes dataset as fallback...")
    np.random.seed(42)
    n_samples = 768
    data = {
        'Pregnancies': np.random.randint(0, 17, n_samples),
        'Glucose': np.random.randint(40, 200, n_samples),
        'BloodPressure': np.random.randint(30, 130, n_samples),
        'SkinThickness': np.random.randint(0, 99, n_samples),
        'Insulin': np.random.randint(0, 846, n_samples),
        'BMI': np.random.uniform(15.0, 67.1, n_samples),
        'DiabetesPedigreeFunction': np.random.uniform(0.078, 2.42, n_samples),
        'Age': np.random.randint(21, 81, n_samples)
    }
    df = pd.DataFrame(data)
    # Simple linear combination for Outcome
    logits = (df['Glucose'] * 0.04 + df['BMI'] * 0.08 + df['Age'] * 0.02 - 10)
    probs = 1 / (1 + np.exp(-logits))
    df['Outcome'] = (probs > np.random.uniform(0, 1, n_samples)).astype(int)
    df.to_csv(DIABETES_PATH, index=False)
    print("Synthetic diabetes dataset generated.")

def generate_synthetic_heart():
    print("Generating synthetic heart disease dataset as fallback...")
    np.random.seed(42)
    n_samples = 303
    data = {
        'age': np.random.randint(29, 78, n_samples),
        'sex': np.random.randint(0, 2, n_samples),
        'cp': np.random.randint(1, 5, n_samples),
        'trestbps': np.random.randint(94, 200, n_samples),
        'chol': np.random.randint(126, 564, n_samples),
        'fbs': np.random.randint(0, 2, n_samples),
        'restecg': np.random.randint(0, 3, n_samples),
        'thalach': np.random.randint(71, 203, n_samples),
        'exang': np.random.randint(0, 2, n_samples),
        'oldpeak': np.random.uniform(0.0, 6.2, n_samples),
        'slope': np.random.randint(1, 4, n_samples),
        'ca': np.random.randint(0, 4, n_samples).astype(str),
        'thal': np.random.choice(['3.0', '6.0', '7.0'], n_samples)
    }
    df = pd.DataFrame(data)
    logits = (df['age'] * 0.02 + df['cp'] * 0.5 + df['trestbps'] * 0.01 + 
              df['oldpeak'] * 0.8 - df['thalach'] * 0.03 - 2)
    probs = 1 / (1 + np.exp(-logits))
    df['target'] = (probs > np.random.uniform(0, 1, n_samples)).astype(int)
    df.to_csv(HEART_PATH, index=False, header=False)
    print("Synthetic heart disease dataset generated.")

def train_and_evaluate(X, y, feature_names):
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    models = {
        "Logistic Regression": LogisticRegression(random_state=42, max_iter=1000),
        "Decision Tree": DecisionTreeClassifier(random_state=42, max_depth=5),
        "Random Forest": RandomForestClassifier(random_state=42, n_estimators=100, max_depth=6),
        "SVM": SVC(random_state=42, probability=True, kernel='rbf')
    }
    
    results = {}
    best_acc = 0
    best_name = None
    best_model = None
    
    for name, model in models.items():
        model.fit(X_train_scaled, y_train)
        preds = model.predict(X_test_scaled)
        acc = accuracy_score(y_test, preds)
        results[name] = round(acc * 100, 2)
        print(f"  {name} Accuracy: {results[name]}%")
        
        if acc > best_acc:
            best_acc = acc
            best_name = name
            best_model = model
            
    print(f"Best model selected: {best_name} ({results[best_name]}%)")
    
    # Feature Importances
    feature_importance = {}
    if hasattr(best_model, 'feature_importances_'):
        importances = best_model.feature_importances_
    elif hasattr(best_model, 'coef_'):
        importances = np.abs(best_model.coef_[0])
    else:
        # SVM rbf fallback: train Random Forest for display importances
        rf = RandomForestClassifier(random_state=42, n_estimators=100)
        rf.fit(X_train_scaled, y_train)
        importances = rf.feature_importances_
        
    # Normalize
    importances_sum = sum(importances)
    if importances_sum > 0:
        importances = [round((val / importances_sum) * 100, 2) for val in importances]
    else:
        importances = [round(100 / len(feature_names), 2) for _ in feature_names]
        
    for name, imp in zip(feature_names, importances):
        feature_importance[name] = imp
        
    feature_importance = dict(sorted(feature_importance.items(), key=lambda item: item[1], reverse=True))
    
    return best_model, scaler, best_name, results, feature_importance

def main():
    download_data()
    
    metadata = {}
    
    # --- DIABETES PIPELINE ---
    print("\n--- Training Diabetes Models ---")
    df_db = pd.read_csv(DIABETES_PATH)
    db_features = ['Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI', 'DiabetesPedigreeFunction', 'Age']
    X_db = df_db[db_features].values
    y_db = df_db['Outcome'].values
    
    db_model, db_scaler, db_best_name, db_results, db_feature_imp = train_and_evaluate(X_db, y_db, db_features)
    
    with open(f"{BACKEND_ML_DIR}/diabetes_model.pkl", "wb") as f:
        pickle.dump(db_model, f)
    with open(f"{BACKEND_ML_DIR}/diabetes_scaler.pkl", "wb") as f:
        pickle.dump(db_scaler, f)
        
    metadata["diabetes"] = {
        "best_model": db_best_name,
        "model_accuracies": db_results,
        "feature_importance": db_feature_imp
    }
    
    # --- HEART DISEASE PIPELINE ---
    print("\n--- Training Heart Disease Models ---")
    heart_columns = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg', 'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal', 'target']
    
    try:
        df_heart = pd.read_csv(HEART_PATH, names=heart_columns, na_values="?")
    except Exception as e:
        df_heart = pd.read_csv(HEART_PATH)
        if len(df_heart.columns) == 14:
            df_heart.columns = heart_columns
            
    df_heart = df_heart.replace('?', np.nan)
    df_heart = df_heart.apply(pd.to_numeric, errors='coerce')
    df_heart = df_heart.fillna(df_heart.median())
    df_heart['target'] = df_heart['target'].apply(lambda x: 1 if x > 0 else 0)
    
    heart_features = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg', 'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal']
    X_ht = df_heart[heart_features].values
    y_ht = df_heart['target'].values
    
    ht_model, ht_scaler, ht_best_name, ht_results, ht_feature_imp = train_and_evaluate(X_ht, y_ht, heart_features)
    
    with open(f"{BACKEND_ML_DIR}/heart_model.pkl", "wb") as f:
        pickle.dump(ht_model, f)
    with open(f"{BACKEND_ML_DIR}/heart_scaler.pkl", "wb") as f:
        pickle.dump(ht_scaler, f)
        
    metadata["heart"] = {
        "best_model": ht_best_name,
        "model_accuracies": ht_results,
        "feature_importance": ht_feature_imp
    }
    
    with open(f"{BACKEND_ML_DIR}/ml_metadata.json", "w") as f:
        json.dump(metadata, f, indent=4)
        
    print("\nTraining completed successfully! Saved models and metadata.json to backend/ml_models/")

if __name__ == "__main__":
    main()
