import io

import torch
from fastapi.testclient import TestClient
from PIL import Image

from imgclf import app as app_module
from imgclf.model import build_model
from imgclf.utils import save_json


def test_health_and_predict(tmp_path, monkeypatch):
    model_path, classes_path = tmp_path / "m.pt", tmp_path / "c.json"
    torch.save(build_model(2, pretrained=False).state_dict(), model_path)
    save_json(classes_path, {"classes": ["ants", "bees"]})
    monkeypatch.setattr(app_module, "MODEL_PATH", str(model_path))
    monkeypatch.setattr(app_module, "CLASSES_PATH", str(classes_path))

    with TestClient(app_module.app) as client:
        assert client.get("/health").json()["model_loaded"] is True
        buf = io.BytesIO()
        Image.new("RGB", (300, 300), "green").save(buf, format="JPEG")
        r = client.post("/predict", files={"file": ("x.jpg", buf.getvalue(), "image/jpeg")})
        assert r.status_code == 200 and r.json()["label"] in {"ants", "bees"}
        assert client.post("/predict", files={"file": ("x.txt", b"nope", "text/plain")}).status_code == 400
