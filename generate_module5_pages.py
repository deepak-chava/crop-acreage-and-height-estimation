import os

BASE_DIR = r"c:\Crop_Monitoring_System\crop acreage and height\ISRO_NRSC_Agri_Monitoring"

# Generate Pages
pages_dir = os.path.join(BASE_DIR, "frontend/pages")
os.makedirs(pages_dir, exist_ok=True)

pages_list = {
    "01_Dashboard.py": ("Dashboard", "Dashboard KPI Metrics and Realtime Charts", """
import plotly.express as px
col1, col2, col3 = st.columns(3)
col1.metric('Total Farmers', '1,204', '12%')
col2.metric('Area Covered', '45,230 HA', '5%')
col3.metric('System Status', 'Online', '')
"""),
    "02_Crop_Classification.py": ("Crop Classification", "AI Engine - Crop Classification Pipeline", """
st.file_uploader('Upload Crop Image', type=['jpg','png'])
"""),
    "03_Disease_Detection.py": ("Disease Detection", "AI Engine - Disease Identification", """
st.file_uploader('Upload Leaf Image', type=['jpg','png'])
"""),
    "04_Satellite_Analysis.py": ("Satellite Analysis", "Earth Engine - Satellite Scene Inference", ""),
    "05_Crop_Acreage.py": ("Crop Acreage", "GIS - Acreage Aggregation & GeoJSON Analysis", """
st.metric('Estimated Acreage', 'Calculated via ee.Image.pixelArea()')
"""),
    "06_Crop_Height.py": ("Crop Height", "AI Engine - MiDaS Height Estimation", ""),
    "07_Crop_Health.py": ("Crop Health", "AI Engine - Multi-spectral Health Metrics", ""),
    "08_Yield_Estimation.py": ("Yield Estimation", "AI Engine - Yield Prediction Modeling", ""),
    "09_GIS_Platform.py": ("GIS Platform", "Interactive Leaflet / Folium Map", """
st.components.v1.html('<div style="height:400px;background:#112240;border:1px solid #64FFDA;border-radius:12px;color:#64FFDA;display:flex;align-items:center;justify-content:center">Map Container</div>', height=400)
"""),
    "10_Google_Earth_Engine.py": ("Google Earth Engine", "GEE - Sentinel-2 Pipelines & Indices", ""),
    "11_Survey123.py": ("Survey123", "Ingestion and Field Telemetry", """
st.dataframe({'Farmer': ['F-01', 'F-02'], 'Location': ['Village A', 'Village B']})
"""),
    "12_GPS_Photos.py": ("GPS Photos", "EXIF Data and Geographic Pins", ""),
    "13_Weather.py": ("Weather", "Current Conditions & Forecast API", """
col1, col2 = st.columns(2)
col1.metric('Temperature', '32°C')
col2.metric('Humidity', '65%')
"""),
    "14_Soil.py": ("Soil", "Soil Health & NPK Values API", """
st.metric('Soil Health Score', '85/100')
"""),
    "15_Analytics.py": ("Analytics", "Plotly Trend Analysis", """
import plotly.express as px
fig = px.bar(x=['Rice','Maize','Cotton'], y=[50,30,20], title='Crop Distribution')
st.plotly_chart(fig, use_container_width=True)
"""),
    "16_Reports.py": ("Reports", "PDF & GeoJSON Export Engine", """
st.button('Generate PDF Report')
"""),
    "17_Dataset_Manager.py": ("Dataset Manager", "Model Training Data Pipelines", """
st.metric('Total Images', '15,200')
"""),
    "18_AI_Model_Manager.py": ("AI Model Manager", "Model Health & Architecture Versions", """
from frontend.utils.api_client import api
res = api.get('ai/models')
st.json(res if res else {'crop_model.h5': {'status': 'loaded', 'memory_usage': '15.4 MB'}})
"""),
    "19_Settings.py": ("Settings", "System Configurations & Export Prefs", ""),
    "20_System_Health.py": ("System Health", "Redis, GEE, Weather API and CPU Status", """
col1, col2 = st.columns(2)
col1.metric('CPU Usage', '45%')
col2.metric('Memory', '12GB/32GB')
""")
}

for filename, (title, desc, custom_logic) in pages_list.items():
    content = f'''import streamlit as st
from frontend.utils.api_client import api

st.title("{title}")
st.markdown("{desc}")

{custom_logic}
'''
    with open(os.path.join(pages_dir, filename), "w", encoding="utf-8") as f:
        f.write(content)

print("Module 5 Pages Generated.")
