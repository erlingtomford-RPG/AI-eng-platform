import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

def train(dataset_path, model_path="models/model.pkl"):
    df = pd.read_csv(dataset_path)
    X = df.drop('target', axis=1)
    y = df['target']
    model = RandomForestClassifier()
    model.fit(X, y)
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(model, model_path)
    return model.score(X, y)
