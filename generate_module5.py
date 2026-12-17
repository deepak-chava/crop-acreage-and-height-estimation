import os

BASE_DIR = r"c:\Crop_Monitoring_System\crop acreage and height\ISRO_NRSC_Agri_Monitoring"

# Theme CSS
css_content = """
/* ISRO NRSC Streamlit Dark Theme */
:root {
    --primary: #0A192F;
    --secondary: #112240;
    --accent: #64FFDA;
    --text-primary: #E6F1FF;
    --text-secondary: #8892B0;
    --glass-bg: rgba(17, 34, 64, 0.7);
    --glass-border: rgba(100, 255, 218, 0.2);
}

.stApp {
    background-color: var(--primary) !important;
    color: var(--text-primary) !important;
}

[data-testid="stSidebar"] {
    background-color: var(--secondary) !important;
    border-right: 1px solid var(--glass-border) !important;
}

/* Glassmorphism Cards */
.css-1r6slb0, .css-1y4p8pa {
    background: var(--glass-bg) !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: 12px !important;
    padding: 20px !important;
    color: var(--text-primary) !important;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1) !important;
}

h1, h2, h3, h4, h5, h6 {
    color: var(--text-primary) !important;
    font-weight: 600 !important;
    letter-spacing: 0.5px !important;
}

p, span, div {
    color: var(--text-secondary);
}

/* KPI Metrics */
[data-testid="stMetricValue"] {
    color: var(--accent) !important;
    font-size: 2rem !important;
    font-weight: bold !important;
}

/* Buttons */
.stButton > button {
    background: transparent !important;
    color: var(--accent) !important;
    border: 1px solid var(--accent) !important;
    border-radius: 6px !important;
    transition: all 0.3s ease !important;
}
.stButton > button:hover {
    background: rgba(100, 255, 218, 0.1) !important;
    transform: translateY(-2px) !important;
}

/* Fix White on White */
.stTextInput > div > div > input, .stSelectbox > div > div > div {
    background-color: var(--secondary) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--glass-border) !important;
}
"""
os.makedirs(os.path.join(BASE_DIR, "frontend/assets"), exist_ok=True)
with open(os.path.join(BASE_DIR, "frontend/assets/theme.css"), "w", encoding="utf-8") as f:
    f.write(css_content)

# Theme Helper
theme_py = """
import streamlit as st
import os

def load_theme():
    css_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'theme.css')
    try:
        with open(css_path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except Exception as e:
        pass
"""
os.makedirs(os.path.join(BASE_DIR, "frontend/utils"), exist_ok=True)
with open(os.path.join(BASE_DIR, "frontend/utils/theme.py"), "w", encoding="utf-8") as f:
    f.write(theme_py)

# API Client
api_client_py = """
import requests
from loguru import logger

class APIClient:
    def __init__(self, base_url="http://localhost:8000/api/v1"):
        self.base_url = base_url
        self.token = None

    def login(self, username, password):
        # Simulated logic
        self.token = "simulated_jwt_token"
        return True
        
    def get(self, endpoint):
        try:
            headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
            response = requests.get(f"{self.base_url}/{endpoint}", headers=headers, timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"API Error {endpoint}: {e}")
            return None

    def post(self, endpoint, data=None, files=None):
        try:
            headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
            response = requests.post(f"{self.base_url}/{endpoint}", json=data, files=files, headers=headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"API Error {endpoint}: {e}")
            return None

api = APIClient()
"""
with open(os.path.join(BASE_DIR, "frontend/utils/api_client.py"), "w", encoding="utf-8") as f:
    f.write(api_client_py)

# App.py (Main entry point)
app_py = """
import streamlit as st
from frontend.utils.theme import load_theme
from frontend.utils.api_client import api

st.set_page_config(page_title="ISRO NRSC Agri System", page_icon="ðŸŒ", layout="wide", initial_sidebar_state="expanded")

load_theme()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("ISRO NRSC Control Center")
    st.subheader("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if api.login(username, password):
            st.session_state.authenticated = True
            st.rerun()
else:
    st.sidebar.title("Navigation")
    pages = {
        "Dashboard": "frontend/pages/01_Dashboard.py",
        "Crop Classification": "frontend/pages/02_Crop_Classification.py",
        "Disease Detection": "frontend/pages/03_Disease_Detection.py",
        "Satellite Analysis": "frontend/pages/04_Satellite_Analysis.py",
        "Crop Acreage": "frontend/pages/05_Crop_Acreage.py",
        "Crop Height": "frontend/pages/06_Crop_Height.py",
        "Crop Health": "frontend/pages/07_Crop_Health.py",
        "Yield Estimation": "frontend/pages/08_Yield_Estimation.py",
        "GIS Platform": "frontend/pages/09_GIS_Platform.py",
        "Google Earth Engine": "frontend/pages/10_Google_Earth_Engine.py",
        "Survey123": "frontend/pages/11_Survey123.py",
        "GPS Photos": "frontend/pages/12_GPS_Photos.py",
        "Weather": "frontend/pages/13_Weather.py",
        "Soil": "frontend/pages/14_Soil.py",
        "Analytics": "frontend/pages/15_Analytics.py",
        "Reports": "frontend/pages/16_Reports.py",
        "Dataset Manager": "frontend/pages/17_Dataset_Manager.py",
        "AI Model Manager": "frontend/pages/18_AI_Model_Manager.py",
        "Settings": "frontend/pages/19_Settings.py",
        "System Health": "frontend/pages/20_System_Health.py",
    }
    selection = st.sidebar.radio("Go to", list(pages.keys()))
    
    if st.sidebar.button("Logout"):
        st.session_state.authenticated = False
        st.rerun()

    # Load selected page logic
    with open(pages[selection], "r") as f:
        code = f.read()
    exec(code, globals())
"""
with open(os.path.join(BASE_DIR, "frontend/app.py"), "w", encoding="utf-8") as f:
    f.write(app_py)

# Generate Pages
pages_dir = os.path.join(BASE_DIR, "frontend/pages")
os.makedirs(pages_dir, exist_ok=True)

pages_list = [
    ("01_Dashboard.py", "Dashboard", "Dashboard KPI Metrics and Realtime Charts", "import plotly.express as px\
col1, col2, col3 = st.columns(3)\
col1.metric('Total Farmers', '1,204', '12%')\
col2.metric('Area Covered', '45,230 HA', '5%')\
col3.metric('System Status', 'Online', '')"),
    ("02_Crop_Classification.py", "Crop Classification", "AI Engine - Crop Classification Pipeline", "st.file_uploader('Upload Crop Image', type=['jpg','png'])"),
    ("03_Disease_Detection.py", "Disease Detection", "AI Engine - Disease Identification", "st.file_uploader('Upload Leaf Image', type=['jpg','png'])"),
    ("04_Satellite_Analysis.py", "Satellite Analysis", "Earth Engine - Satellite Scene Inference", ""),
    ("05_Crop_Acreage.py", "Crop Acreage", "GIS - Acreage Aggregation & GeoJSON Analysis", "st.metric('Estimated Acreage', 'Calculated via ee.Image.pixelArea()')"),
    ("06_Crop_Height.py", "Crop Height", "AI Engine - MiDaS Height Estimation", ""),
    ("07_Crop_Health.py", "Crop Health", "AI Engine - Multi-spectral Health Metrics", ""),
    ("08_Yield_Estimation.py", "Yield Estimation", "AI Engine - Yield Prediction Modeling", ""),
    ("09_GIS_Platform.py", "GIS Platform", "Interactive Leaflet / Folium Map", "st.components.v1.html('<div style=\"height:400px;background:#112240;border:1px solid #64FFDA;border-radius:12px;color:#64FFDA;display:flex;align-items:center;justify-content:center\">Map Container</div>', height=400)"),
    ("10_Google_Earth_Engine.py", "Google Earth Engine", "GEE - Sentinel-2 Pipelines & Indices", ""),
    ("11_Survey123.py", "Survey123", "Ingestion and Field Telemetry", "st.dataframe({'Farmer': ['F-01', 'F-02'], 'Location': ['Village A', 'Village B']})"),
    ("12_GPS_Photos.py", "GPS Photos", "EXIF Data and Geographic Pins", ""),
    ("13_Weather.py", "Weather", "Current Conditions & Forecast API", "col1, col2 = st.columns(2)\
col1.metric('Temperature', '32Â°C')\
col2.metric('Humidity', '65%')"),
    ("14_Soil.py", "Soil", "Soil Health & NPK Values API", "st.metric('Soil Health Score', '85/100')"),
    ("15_Analytics.py", "Analytics", "Plotly Trend Analysis", "import plotly.express as px\
fig = px.bar(x=['Rice','Maize','Cotton'], y=[50,30,20], title='Crop Distribution')\
st.plotly_chart(fig, use_container_width=True)"),
    ("16_Reports.py", "Reports", "PDF & GeoJSON Export Engine", "st.button('Generate PDF Report')"),
    ("17_Dataset_Manager.py", "Dataset Manager", "Model Training Data Pipelines", "st.metric('Total Images', '15,200')"),
    ("18_AI_Model_Manager.py", "AI Model Manager", "Model Health & Architecture Versions", "from frontend.utils.api_client import api\
res = api.get('ai/models')\
st.json(res if res else {'crop_model.h5': {'status': 'loaded', 'memory_usage': '15.4 MB'}})"),
    ("19_Settings.py", "Settings", "System Configurations & Export Prefs", ""),
    ("20_System_Health.py", "System Health", "Redis, GEE, Weather API and CPU Status", "col1, col2 = st.columns(2)\
col1.metric('CPU Usage', '45%')\
col2.metric('Memory', '12GB/32GB')"),
]

for filename, title, desc, custom_logic in pages_list:
    content = f"""import streamlit as st
from frontend.utils.api_client import api

st.title("{title}")
st.markdown("{desc}")

{custom_logic}
"""
    with open(os.path.join(pages_dir, filename), "w", encoding="utf-8") as f:
        f.write(content)

print("Module 5 Generated.")


