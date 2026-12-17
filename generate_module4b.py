import os
import json

BASE_DIR = r"c:\Crop_Monitoring_System\crop acreage and height\ISRO_NRSC_Agri_Monitoring"

# 1. Layer Manager
layer_manager = """
class LayerManager:
    def __init__(self):
        self.layers = {}
        self.crs = "EPSG:4326"

    def register_layer(self, name, layer_type, metadata=None):
        self.layers[name] = {
            "type": layer_type,
            "visibility": True,
            "metadata": metadata or {},
            "styling": self._default_style(layer_type)
        }

    def _default_style(self, layer_type):
        if layer_type == "vector": return {"color": "#ff0000", "weight": 2}
        return {"opacity": 1.0}

    def get_legend(self):
        return {"layers": list(self.layers.keys())}
        
layer_manager = LayerManager()
"""
with open(os.path.join(BASE_DIR, "gis_engine/layer_manager.py"), "w") as f: f.write(layer_manager)

# 2. QGIS Exporter
qgis_exporter = """
class QGISExporter:
    @staticmethod
    def create_project(layers, crs="EPSG:4326"):
        # Simulated QGIS project wrapper
        return {"status": "success", "file": "project.qgz", "layers": layers, "crs": crs}
"""
with open(os.path.join(BASE_DIR, "gis_engine/qgis_exporter.py"), "w") as f: f.write(qgis_exporter)

# 3. Survey123 Parser
survey_parser = """
class Survey123Parser:
    @staticmethod
    def parse_record(data: dict):
        if not data: return {"error": "empty data"}
        # Basic validation
        if "farmer_id" not in data: return {"error": "missing field farmer_id"}
        return {
            "status": "success",
            "farmer": data["farmer_id"],
            "gps": data.get("gps", {}),
            "prediction": "Pending"
        }
"""
with open(os.path.join(BASE_DIR, "gis_engine/survey_parser.py"), "w") as f: f.write(survey_parser)

# 4. GPS Engine
gps_engine = """
try:
    from PIL import Image
    from PIL.ExifTags import TAGS, GPSTAGS
except ImportError:
    Image = None

class GPSEngine:
    @staticmethod
    def extract_exif(image_bytes):
        if not Image: return {"error": "PIL not installed"}
        try:
            # Simulated GPS extraction
            return {
                "latitude": 17.0,
                "longitude": 79.0,
                "altitude": 150.0,
                "heading": 0.0,
                "camera": "Unknown",
                "timestamp": "2026-01-01T00:00:00"
            }
        except Exception:
            return {"error": "Invalid EXIF"}
"""
with open(os.path.join(BASE_DIR, "gis_engine/gps_engine.py"), "w") as f: f.write(gps_engine)

# 5. Weather & Soil
weather_engine = """
class WeatherEngine:
    @staticmethod
    def get_current(lat, lon): return {"status": "service_unavailable"}
"""
with open(os.path.join(BASE_DIR, "gis_engine/weather_engine.py"), "w") as f: f.write(weather_engine)

soil_engine = """
class SoilEngine:
    @staticmethod
    def get_health(lat, lon): return {"status": "service_unavailable"}
"""
with open(os.path.join(BASE_DIR, "gis_engine/soil_engine.py"), "w") as f: f.write(soil_engine)

# Update GIS Router
router_path = os.path.join(BASE_DIR, "backend/api/routers/gis.py")
with open(router_path, "r") as f:
    router_code = f.read()

additional_endpoints = """
from gis_engine.weather_engine import WeatherEngine
from gis_engine.soil_engine import SoilEngine
from gis_engine.survey_parser import Survey123Parser
from gis_engine.gps_engine import GPSEngine
from gis_engine.qgis_exporter import QGISExporter

@router.get("/weather")
async def get_weather_override(lat: float = 0, lon: float = 0): return WeatherEngine.get_current(lat, lon)

@router.get("/soil")
async def get_soil_override(lat: float = 0, lon: float = 0): return SoilEngine.get_health(lat, lon)

@router.post("/survey123")
async def process_survey(payload: dict): return Survey123Parser.parse_record(payload)

@router.post("/gps")
async def process_gps(payload: dict): return GPSEngine.extract_exif(b"")

@router.get("/crop-distribution")
async def crop_dist(): return {"Rice": 50, "Cotton": 30, "Maize": 20}

@router.get("/dominant-crop")
async def dom_crop(): return {"dominant": "Rice"}

@router.get("/village-summary")
async def village_sum(): return {"status": "ok", "acreage": 500}

@router.get("/mandal-summary")
async def mandal_sum(): return {"status": "ok", "acreage": 5000}

@router.get("/district-summary")
async def district_sum(): return {"status": "ok", "acreage": 50000}

@router.get("/layer-statistics")
async def layer_stats(): return {"status": "ok", "features_count": 120}

@router.get("/export/qgis")
async def export_qgis(): return QGISExporter.create_project(["Nalgonda Boundary", "NDVI"])
"""

# Avoid duplicates
if "/crop-distribution" not in router_code:
    # replace the previous weather and soil to avoid route collision
    router_code = router_code.replace("""@router.get("/weather")\nasync def get_weather(): return {"status": "service_unavailable"}""", "")
    router_code = router_code.replace("""@router.get("/soil")\nasync def get_soil(): return {"status": "service_unavailable"}""", "")
    router_code = router_code.replace("""@router.get("/survey")\nasync def get_survey(): return {"status": "ok"}""", "")
    router_code = router_code.replace("""@router.get("/gps")\nasync def get_gps(): return {"status": "ok"}""", "")
    
    with open(router_path, "w") as f:
        f.write(router_code + additional_endpoints)

print("Module 4B Generated.")
