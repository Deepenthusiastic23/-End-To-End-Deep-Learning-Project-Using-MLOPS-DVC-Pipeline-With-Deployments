import io
import os
from contextlib import asynccontextmanager
from typing import Annotated

import torch
from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from imgclf.model import build_model, eval_transform
from imgclf.utils import load_json, read_yaml

MODEL_PATH = os.getenv("MODEL_PATH", "artifacts/training/model.pt")
CLASSES_PATH = os.getenv("CLASSES_PATH", "artifacts/training/classes.json")
PARAMS_PATH = os.getenv("PARAMS_PATH", "params.yaml")

state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    params = read_yaml(PARAMS_PATH)
    classes = load_json(CLASSES_PATH)["classes"]
    model = build_model(len(classes), freeze_backbone=False, pretrained=False)
    model.load_state_dict(torch.load(MODEL_PATH, map_location="cpu"))
    model.eval()
    state.update(model=model, classes=classes, tf=eval_transform(params["IMAGE_SIZE"]))
    yield
    state.clear()


app = FastAPI(title="Image Classifier", version="1.0.0", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": "model" in state}


@app.post("/predict")
async def predict(file: Annotated[UploadFile, File()]):
    try:
        img = Image.open(io.BytesIO(await file.read())).convert("RGB")
    except UnidentifiedImageError:
        raise HTTPException(status_code=400, detail="Uploaded file is not a valid image")
    x = state["tf"](img).unsqueeze(0)
    with torch.no_grad():
        probs = torch.softmax(state["model"](x), dim=1)[0]
    idx = int(probs.argmax())
    return {
        "label": state["classes"][idx],
        "confidence": round(float(probs[idx]), 4),
        "probabilities": {c: round(float(p), 4) for c, p in zip(state["classes"], probs)},
    }
