import os

BASE_DIR = r"c:\Crop_Monitoring_System\crop acreage and height\ISRO_NRSC_Agri_Monitoring"

DIRS = [
    "backend/ai",
    "models_storage"
]

for d in DIRS:
    os.makedirs(os.path.join(BASE_DIR, d), exist_ok=True)

with open(os.path.join(BASE_DIR, "backend/ai/__init__.py"), "w") as f: f.write("")

# Image Processing
img_proc = """
import io
import time
from typing import Any
from loguru import logger
import numpy as np
try:
    from PIL import Image, ExifTags
except ImportError:
    Image = None

def fix_exif_orientation(image: 'Image.Image') -> 'Image.Image':
    if not Image: return image
    try:
        for orientation in ExifTags.TAGS.keys():
            if ExifTags.TAGS[orientation] == 'Orientation':
                break
        exif = image._getexif()
        if exif is not None:
            if exif[orientation] == 3: image = image.rotate(180, expand=True)
            elif exif[orientation] == 6: image = image.rotate(270, expand=True)
            elif exif[orientation] == 8: image = image.rotate(90, expand=True)
    except Exception:
        pass
    return image

def preprocess_image(image_bytes: bytes, target_size: tuple = (224, 224)) -> np.ndarray | None:
    if not Image:
        logger.error("PIL not installed.")
        return None
    try:
        image = Image.open(io.BytesIO(image_bytes))
        if image.mode != "RGB":
            image = image.convert("RGB")
        image = fix_exif_orientation(image)
        image = image.resize(target_size)
        img_array = np.array(image) / 255.0
        return np.expand_dims(img_array, axis=0)
    except Exception as e:
        logger.error(f"Image preprocessing failed: {e}")
        return None
"""
with open(os.path.join(BASE_DIR, "backend/ai/image_processing.py"), "w") as f: f.write(img_proc)

# Manager
mgr_proc = """
import os
from loguru import logger
from typing import Dict, Any

class AIModelManager:
    def __init__(self, models_dir: str = "models_storage"):
        self.models_dir = models_dir
        self.models: Dict[str, Any] = {}
        self.metadata: Dict[str, dict] = {}
        
    def discover_models(self):
        expected = ["crop_model.h5", "disease_model.h5", "satellite_model.h5", "midas_v21_small.pt"]
        for model_name in expected:
            self.load_model(model_name)
            
    def load_model(self, model_name: str) -> bool:
        path = os.path.join(self.models_dir, model_name)
        if not os.path.exists(path):
            logger.warning(f"Model {model_name} not found at {path}.")
            self.metadata[model_name] = {"status": "unavailable", "loaded": False}
            return False
        
        try:
            if model_name.endswith('.h5'):
                try:
                    import tensorflow as tf
                    self.models[model_name] = tf.keras.models.load_model(path)
                except ImportError:
                    logger.error("TensorFlow not installed. Cannot load .h5 models.")
                    return False
            elif model_name.endswith('.pt'):
                try:
                    import torch
                    self.models[model_name] = torch.load(path)
                except ImportError:
                    logger.error("PyTorch not installed. Cannot load .pt models.")
                    return False
                    
            self.metadata[model_name] = {"status": "loaded", "loaded": True, "path": path}
            logger.info(f"Successfully loaded model: {model_name}")
            return True
        except Exception as e:
            logger.error(f"Error loading {model_name}: {e}")
            self.metadata[model_name] = {"status": "corrupt", "loaded": False, "error": str(e)}
            return False
            
    def unload_model(self, model_name: str):
        if model_name in self.models:
            del self.models[model_name]
            self.metadata[model_name] = {"status": "unloaded", "loaded": False}
            
    def get_model(self, model_name: str):
        return self.models.get(model_name)
        
    def get_status(self) -> dict:
        return self.metadata

model_manager = AIModelManager()
# Initialize on boot
model_manager.discover_models()
"""
with open(os.path.join(BASE_DIR, "backend/ai/manager.py"), "w") as f: f.write(mgr_proc)

# Pipelines
pipe_proc = """
import time
import numpy as np
from backend.ai.manager import model_manager
from backend.ai.image_processing import preprocess_image
from loguru import logger

def build_error_response(model_name: str, message: str) -> dict:
    return {
        "status": "model_not_loaded",
        "required_model": model_name,
        "message": message,
        "prediction": None
    }

def build_success_response(model_name: str, pred_data: dict, confidence: float, top: dict, inference_time: float) -> dict:
    return {
        "status": "success",
        "prediction": pred_data,
        "confidence": confidence,
        "top_predictions": top,
        "model_name": model_name,
        "model_version": "1.0",
        "inference_time": inference_time,
        "timestamp": time.time(),
        "metadata": {}
    }

class UnifiedPredictionPipeline:
    @staticmethod
    async def predict(task: str, image_bytes: bytes) -> dict:
        model_map = {
            "crop": "crop_model.h5",
            "disease": "disease_model.h5",
            "satellite": "satellite_model.h5",
            "growth_stage": "growth_model.h5",
            "crop_health": "health_model.h5",
            "crop_height": "midas_v21_small.pt",
            "yield": "yield_model.h5"
        }
        
        target_model = model_map.get(task)
        if not target_model:
            return build_error_response("unknown", "Invalid task provided.")
            
        model = model_manager.get_model(target_model)
        if model is None:
            return build_error_response(target_model, f"Model {target_model} is unavailable. Upload the model binary into models_storage/ to activate this feature.")
            
        tensor = preprocess_image(image_bytes)
        if tensor is None:
            return build_error_response(target_model, "Invalid or unsupported image format.")
            
        start_time = time.time()
        try:
            # Native Inference Hooks
            if hasattr(model, 'predict'):
                preds = model.predict(tensor)
            elif callable(model):
                import torch
                preds = model(torch.tensor(tensor)).detach().numpy()
            else:
                raise ValueError("Unsupported model structure.")
                
            inference_time = (time.time() - start_time) * 1000.0
            
            top_class = int(np.argmax(preds[0]))
            confidence = float(preds[0][top_class])
            top_3 = {f"class_{i}": float(preds[0][i]) for i in np.argsort(preds[0])[-3:][::-1]}
            
            pred_data = {"class_index": top_class, "task": task}
            return build_success_response(target_model, pred_data, confidence, top_3, inference_time)
            
        except Exception as e:
            logger.error(f"Inference error on {target_model}: {e}")
            return build_error_response(target_model, f"Inference error: {str(e)}")
"""
with open(os.path.join(BASE_DIR, "backend/ai/pipelines.py"), "w") as f: f.write(pipe_proc)

# API Router
ai_router = """
from fastapi import APIRouter, File, UploadFile
from backend.ai.pipelines import UnifiedPredictionPipeline
from backend.ai.manager import model_manager

router = APIRouter()

@router.get("/models")
async def list_models(): return model_manager.get_status()

@router.post("/models/reload")
async def reload_models():
    model_manager.discover_models()
    return {"status": "reloaded", "metadata": model_manager.get_status()}

@router.post("/predict/crop")
async def predict_crop(file: UploadFile = File(...)):
    return await UnifiedPredictionPipeline.predict("crop", await file.read())

@router.post("/predict/disease")
async def predict_disease(file: UploadFile = File(...)):
    return await UnifiedPredictionPipeline.predict("disease", await file.read())

@router.post("/predict/satellite")
async def predict_satellite(file: UploadFile = File(...)):
    return await UnifiedPredictionPipeline.predict("satellite", await file.read())

@router.post("/predict/growth-stage")
async def predict_growth(file: UploadFile = File(...)):
    return await UnifiedPredictionPipeline.predict("growth_stage", await file.read())

@router.post("/predict/crop-health")
async def predict_health(file: UploadFile = File(...)):
    return await UnifiedPredictionPipeline.predict("crop_health", await file.read())

@router.post("/predict/crop-height")
async def predict_height(file: UploadFile = File(...)):
    return await UnifiedPredictionPipeline.predict("crop_height", await file.read())

@router.post("/predict/yield")
async def predict_yield(file: UploadFile = File(...)):
    return await UnifiedPredictionPipeline.predict("yield", await file.read())
"""
with open(os.path.join(BASE_DIR, "backend/api/routers/ai.py"), "w") as f: f.write(ai_router)

# Tests
test_ai = """
import pytest
from backend.ai.manager import AIModelManager
from backend.ai.pipelines import UnifiedPredictionPipeline

@pytest.mark.asyncio
async def test_missing_model_returns_standard_response():
    resp = await UnifiedPredictionPipeline.predict("crop", b"fake_bytes")
    assert resp["status"] == "model_not_loaded"
    assert resp["required_model"] == "crop_model.h5"

def test_model_manager_discovery():
    manager = AIModelManager()
    manager.discover_models()
    status = manager.get_status()
    assert "crop_model.h5" in status
    assert status["crop_model.h5"]["status"] == "unavailable"
"""
with open(os.path.join(BASE_DIR, "tests/backend/test_ai.py"), "w") as f: f.write(test_ai)

# Update main.py to include AI router
main_path = os.path.join(BASE_DIR, "backend/main.py")
with open(main_path, "r") as f:
    main_content = f.read()
if "ai.router" not in main_content:
    main_content = main_content.replace("from backend.api.routers import ", "from backend.api.routers import ai, ")
    main_content += '\\napp.include_router(ai.router, prefix="/api/v1/ai", tags=["ai"])'
    with open(main_path, "w") as f:
        f.write(main_content)

print("Module 3 Scaffold Complete.")
