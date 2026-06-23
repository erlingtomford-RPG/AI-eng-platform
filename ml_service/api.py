from fastapi import FastAPI, Query
from pydantic import BaseModel
import joblib
import os
from typing import List

app = FastAPI()

MODEL_PATH = "/models/model.pkl"

class PredictRequest(BaseModel):
    features: List[List[float]]

@app.get("/train")
async def train_get(dataset_path: str):
    if not os.path.exists(dataset_path):
        return {"error": f"Dataset not found: {dataset_path}"}
    from train import train as train_model
    accuracy = train_model(dataset_path, MODEL_PATH)
    return {"status": "trained", "accuracy": accuracy}

@app.post("/predict")
async def predict_post(request: PredictRequest):
    if not os.path.exists(MODEL_PATH):
        return {"error": "Model not trained yet"}
    model = joblib.load(MODEL_PATH)
    preds = model.predict(request.features).tolist()
    return {"predictions": preds}
