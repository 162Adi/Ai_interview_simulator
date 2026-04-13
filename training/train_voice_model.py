import json
import os
import random
import pickle
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score

def generate_mock_audio_features(num_samples=500):
    """
    Generate mock dataset for voice features to train the random forest.
    In production, you'll map real audio to human-graded fluency scores.
    """
    X = []
    y = [] # Contains [fluency_score, confidence_score] bounds 0 to 1
    
    for _ in range(num_samples):
        # A good speaker: high rate, low pause, moderate energy, decent pitch variation
        is_fluent = random.random() > 0.4
        
        if is_fluent:
            rate = random.uniform(2.5, 4.5)
            pause = random.uniform(0.05, 0.2)
            energy = random.uniform(0.05, 0.15)
            pitch = random.uniform(20, 50)
            
            fluency = random.uniform(0.7, 1.0)
            confidence = random.uniform(0.7, 1.0)
        else:
            rate = random.uniform(0.5, 2.0)
            pause = random.uniform(0.3, 0.6)
            energy = random.uniform(0.01, 0.04)
            pitch = random.uniform(5, 15)
            
            fluency = random.uniform(0.1, 0.6)
            confidence = random.uniform(0.1, 0.6)
            
        features = [rate, pause, energy, pitch]
        scores = [fluency, confidence]
        
        X.append(features)
        y.append(scores)
        
    return np.array(X), np.array(y)

def train_voice_model(output_path="../models/voice_model/"):
    print("Generating training data for Voice Model...")
    X, y = generate_mock_audio_features(num_samples=1000)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train Random Forest Regressor for multiple outputs
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    
    print("Training Random Forest...")
    model.fit(X_train, y_train)
    
    preds = model.predict(X_test)
    mse = mean_squared_error(y_test, preds)
    r2 = r2_score(y_test, preds)
    
    print(f"Voice Model Evaluation - MSE: {mse:.4f}, R2: {r2:.4f}")
    
    os.makedirs(output_path, exist_ok=True)
    model_file = os.path.join(output_path, "rf_voice_model.pkl")
    with open(model_file, "wb") as f:
        pickle.dump(model, f)
        
    print(f"Voice model saved to {model_file}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=str, default="../models/voice_model/")
    args = parser.parse_args()
    train_voice_model(args.output)
