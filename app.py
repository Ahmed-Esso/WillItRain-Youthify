"""
Will It Rain? - NASA Weather Station
Streamlit application powered by NASA POWER climate observations and ML forecasting
with deterministic climatology fallback.
"""

import calendar
import hashlib
import os
import sys
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from models.rain_predictor import RainPredictor
from models.weather_models import WeatherModels
from utils.data_loader import generate_demo_data

# Page configuration with dark theme
st.set_page_config(
    page_title="NASA Weather Station",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Egyptian city metadata (coordinates + seasonal climate profiles)
CITY_PROFILES = {
    "Alexandria": {"lat": 31.2001, "lon": 29.9187, "base_temp": 22.0, "coastal": True, "humidity": 72.0, "wind": 14.5},
    "Cairo": {"lat": 30.0444, "lon": 31.2357, "base_temp": 25.5, "coastal": False, "humidity": 52.0, "wind": 11.5},
    "Giza": {"lat": 30.0131, "lon": 31.2089, "base_temp": 25.0, "coastal": False, "humidity": 53.0, "wind": 11.0},
    "Luxor": {"lat": 25.6872, "lon": 32.6396, "base_temp": 30.5, "coastal": False, "humidity": 34.0, "wind": 10.5},
    "Aswan": {"lat": 24.0889, "lon": 32.8998, "base_temp": 32.5, "coastal": False, "humidity": 28.0, "wind": 12.0},
    "Port Said": {"lat": 31.2653, "lon": 32.3019, "base_temp": 21.5, "coastal": True, "humidity": 74.0, "wind": 15.5},
    "Suez": {"lat": 29.9668, "lon": 32.5498, "base_temp": 24.0, "coastal": False, "humidity": 54.0, "wind": 13.5},
    "Mansoura": {"lat": 31.0409, "lon": 31.3785, "base_temp": 22.5, "coastal": False, "humidity": 63.0, "wind": 11.0},
}
CITIES = list(CITY_PROFILES.keys())

# Preserved NASA Mission Control Dark Theme CSS (with contrast & widget fixes)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;900&family=Rajdhani:wght@400;500;600;700&display=swap');

    /* COMPLETE STREAMLIT DARK THEME */
    html, body, .stApp, [data-testid="stAppViewContainer"] {
        background-color: #000000 !important;
        color: #ffffff !important;
        font-family: 'Rajdhani', sans-serif;
    }

    .stApp {
        background-image:
            radial-gradient(circle at 20% 50%, rgba(11, 61, 145, 0.16) 0%, transparent 50%),
            radial-gradient(circle at 80% 80%, rgba(252, 61, 33, 0.10) 0%, transparent 50%),
            radial-gradient(circle at 40% 20%, rgba(11, 61, 145, 0.10) 0%, transparent 40%);
    }

    [data-testid="stSidebar"] {
        background-color: #0B1426 !important;
    }

    [data-testid="stHeader"] {
        background: rgba(0, 0, 0, 0) !important;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}

    /* Selectbox & Date Input dark theme with high contrast */
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background-color: #071327 !important;
        color: #ffffff !important;
        border: 2px solid #0B3D91 !important;
        border-radius: 10px !important;
        font-family: 'Orbitron', monospace !important;
        transition: border-color 0.25s ease, box-shadow 0.25s ease;
    }

    [data-testid="stSelectbox"] [data-baseweb="select"] > div:hover {
        border-color: #FC3D21 !important;
        box-shadow: 0 0 18px rgba(252, 61, 33, 0.35) !important;
    }

    [data-testid="stSelectbox"] [data-baseweb="select"] span,
    [data-testid="stSelectbox"] [data-baseweb="select"] div,
    [data-testid="stSelectbox"] [data-baseweb="select"] input,
    [data-testid="stSelectbox"] svg {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    [data-baseweb="popover"] [role="listbox"],
    [data-baseweb="popover"] ul {
        background-color: #07101f !important;
        border: 2px solid #0B3D91 !important;
        border-radius: 10px !important;
    }

    [data-baseweb="popover"] [role="option"],
    [data-baseweb="popover"] li {
        background-color: #07101f !important;
        color: #ffffff !important;
        font-family: 'Rajdhani', sans-serif !important;
        font-weight: 600 !important;
    }

    [data-baseweb="popover"] [role="option"]:hover,
    [data-baseweb="popover"] li:hover {
        background-color: rgba(11, 61, 145, 0.7) !important;
        color: #ffffff !important;
    }

    [data-baseweb="popover"] [aria-selected="true"] {
        background-color: rgba(252, 61, 33, 0.7) !important;
        color: #ffffff !important;
    }

    /* Date input container & input box */
    [data-testid="stDateInput"] label,
    [data-testid="stDateInput"] label p {
        color: #9EC5FE !important;
        font-family: 'Orbitron', monospace !important;
        font-size: 0.9rem !important;
        letter-spacing: 1.5px !important;
        text-transform: uppercase !important;
    }

    [data-testid="stDateInput"] [data-baseweb="input"],
    [data-testid="stDateInput"] [data-baseweb="base-input"] {
        background-color: #071327 !important;
        border: 2px solid #0B3D91 !important;
        border-radius: 10px !important;
    }

    [data-testid="stDateInput"] input {
        background-color: #071327 !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        font-family: 'Orbitron', monospace !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        padding: 0.7rem 0.9rem !important;
    }

    [data-testid="stDateInput"] [data-baseweb="input"]:hover {
        border-color: #FC3D21 !important;
        box-shadow: 0 0 18px rgba(252, 61, 33, 0.35) !important;
    }

    [data-testid="stDateInput"] svg {
        color: #9EC5FE !important;
        fill: #9EC5FE !important;
    }

    /* Futuristic header */
    .space-header {
        background: linear-gradient(135deg, rgba(11, 61, 145, 0.34), rgba(252, 61, 33, 0.22));
        border: 2px solid rgba(11, 61, 145, 0.58);
        border-radius: 20px;
        padding: 1.6rem 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 0 30px rgba(11, 61, 145, 0.3);
    }

    .space-header-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
    }

    .nasa-logo {
        font-family: 'Orbitron', monospace;
        font-size: 1.8rem;
        font-weight: 900;
        color: #FC3D21;
        text-transform: uppercase;
        letter-spacing: 4px;
        text-shadow: 0 0 20px rgba(252, 61, 33, 0.75);
    }

    .mission-meta {
        text-align: right;
    }

    .mission-time {
        font-family: 'Orbitron', monospace;
        color: #D6E4FF;
        font-size: 0.98rem;
        letter-spacing: 2px;
    }

    .mission-source {
        font-family: 'Orbitron', monospace;
        color: #7EB3FF;
        font-size: 0.75rem;
        letter-spacing: 1.5px;
        margin-top: 0.3rem;
        text-transform: uppercase;
    }

    /* Hero weather display */
    .hero-weather {
        background: rgba(5, 10, 20, 0.75);
        border: 2px solid #0B3D91;
        border-radius: 25px;
        padding: 2.6rem 3rem;
        margin-bottom: 2rem;
        position: relative;
        box-shadow: 0 0 45px rgba(11, 61, 145, 0.4);
    }

    .hero-weather::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, transparent, #FC3D21, transparent);
    }

    .location-display {
        font-family: 'Orbitron', monospace;
        font-size: 2.3rem;
        color: #ffffff;
        font-weight: 700;
        margin-bottom: 0.6rem;
        text-transform: uppercase;
        letter-spacing: 3px;
    }

    .temp-massive {
        font-family: 'Orbitron', monospace;
        font-size: 7rem;
        color: #ffffff;
        font-weight: 900;
        line-height: 1.05;
        text-shadow: 0 0 32px rgba(252, 61, 33, 0.7);
        margin: 0.6rem 0;
    }

    .condition-text {
        font-family: 'Orbitron', monospace;
        font-size: 1.25rem;
        color: #9EC5FE;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 2px;
    }

    /* Data cards */
    .data-card {
        background: rgba(5, 10, 20, 0.78);
        border: 2px solid rgba(11, 61, 145, 0.48);
        border-radius: 20px;
        padding: 1.4rem 1rem;
        text-align: center;
        position: relative;
        transition: all 0.3s ease;
        box-shadow: 0 0 20px rgba(11, 61, 145, 0.22);
    }

    .data-card:hover {
        border-color: #FC3D21;
        box-shadow: 0 0 28px rgba(252, 61, 33, 0.4);
        transform: translateY(-4px);
    }

    .data-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 2px;
        background: linear-gradient(90deg, transparent, #0B3D91, transparent);
    }

    .data-label {
        font-family: 'Orbitron', monospace;
        color: #7EB3FF;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 0.45rem;
    }

    .data-value {
        font-family: 'Orbitron', monospace;
        color: #ffffff;
        font-size: 2rem;
        font-weight: 900;
        text-shadow: 0 0 10px rgba(255, 255, 255, 0.28);
    }

    .data-icon {
        font-size: 2.2rem;
        margin-bottom: 0.45rem;
        filter: drop-shadow(0 0 10px rgba(11, 61, 145, 0.6));
    }

    /* Section headers */
    .section-header {
        font-family: 'Orbitron', monospace;
        font-size: 1.45rem;
        color: #FC3D21;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 3px;
        margin: 2rem 0 1.4rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid rgba(252, 61, 33, 0.35);
        text-shadow: 0 0 10px rgba(252, 61, 33, 0.4);
    }

    /* Hourly forecast panels */
    .hour-panel {
        background: linear-gradient(135deg, rgba(11, 61, 145, 0.28), rgba(0, 0, 0, 0.85));
        border: 2px solid rgba(11, 61, 145, 0.58);
        border-radius: 20px;
        padding: 1.3rem 0.75rem;
        text-align: center;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.5);
        min-height: 180px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }

    .hour-panel:hover {
        border-color: #FC3D21;
        box-shadow: 0 8px 30px rgba(252, 61, 33, 0.45);
        transform: translateY(-6px);
    }

    .hour-label {
        font-family: 'Orbitron', monospace;
        color: #ffffff;
        font-size: 0.95rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
    }

    .hour-icon {
        font-size: 2.6rem;
        margin: 0.6rem 0;
    }

    .hour-temp {
        font-family: 'Orbitron', monospace;
        color: #ffffff;
        font-size: 1.85rem;
        font-weight: 900;
        text-shadow: 0 0 16px rgba(252, 61, 33, 0.75);
    }

    .hour-condition {
        font-family: 'Rajdhani', sans-serif;
        color: #9EC5FE;
        font-size: 0.88rem;
        font-weight: 600;
        margin-top: 0.35rem;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }

    /* Forecast cards */
    .forecast-panel {
        background: rgba(5, 10, 20, 0.78);
        border: 2px solid rgba(11, 61, 145, 0.45);
        border-radius: 20px;
        padding: 1.35rem;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }

    .forecast-panel::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, transparent, #0B3D91, transparent);
    }

    .forecast-panel:hover {
        border-color: #FC3D21;
        box-shadow: 0 0 26px rgba(252, 61, 33, 0.35);
        transform: translateY(-4px);
    }

    .forecast-day {
        font-family: 'Orbitron', monospace;
        color: #FC3D21;
        font-size: 1.15rem;
        font-weight: 700;
        letter-spacing: 2px;
    }

    .forecast-date {
        color: #9EC5FE;
        font-size: 0.9rem;
        font-weight: 600;
        letter-spacing: 1px;
        margin-top: 0.25rem;
    }

    .forecast-temp {
        font-family: 'Orbitron', monospace;
        color: #ffffff;
        font-size: 1.75rem;
        font-weight: 900;
        margin: 0.75rem 0 0.4rem 0;
        text-align: center;
    }

    .forecast-rain {
        font-family: 'Rajdhani', sans-serif;
        color: #9EC5FE;
        font-size: 0.92rem;
        font-weight: 600;
        text-align: center;
        margin-bottom: 0.65rem;
        letter-spacing: 0.5px;
    }

    .forecast-bar {
        height: 6px;
        border-radius: 10px;
        background: linear-gradient(90deg, #0B3D91, #FC3D21);
        box-shadow: 0 0 12px rgba(252, 61, 33, 0.45);
    }

    /* Prediction button */
    .stButton > button {
        background: linear-gradient(135deg, #FC3D21, #ff6b4a) !important;
        color: #ffffff !important;
        font-family: 'Orbitron', monospace !important;
        font-weight: 900 !important;
        font-size: 1.15rem !important;
        border-radius: 14px !important;
        padding: 1rem 2rem !important;
        border: 2px solid #FC3D21 !important;
        box-shadow: 0 0 32px rgba(252, 61, 33, 0.5) !important;
        transition: all 0.3s ease !important;
        text-transform: uppercase !important;
        letter-spacing: 2.5px !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 0 48px rgba(252, 61, 33, 0.85) !important;
        border-color: #ffffff !important;
    }

    /* Prediction results */
    .prediction-box {
        background: rgba(5, 10, 20, 0.88);
        border: 3px solid;
        border-radius: 25px;
        padding: 2.5rem 2rem;
        text-align: center;
        position: relative;
        margin-top: 1.5rem;
    }

    .pred-icon {
        font-size: 5rem;
        margin-bottom: 0.75rem;
    }

    .pred-title {
        font-family: 'Orbitron', monospace;
        font-size: 2.4rem;
        font-weight: 900;
        margin: 0.75rem 0;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    .pred-confidence {
        font-family: 'Orbitron', monospace;
        font-size: 1.65rem;
        font-weight: 700;
        color: #ffffff;
        margin: 0.75rem 0;
    }

    .pred-sub {
        font-family: 'Orbitron', monospace;
        font-size: 1.1rem;
        font-weight: 700;
        margin-top: 0.9rem;
        letter-spacing: 2px;
    }

    /* Tabs */
    [data-baseweb="tab-list"] {
        gap: 0.6rem !important;
        background: rgba(5, 10, 20, 0.85) !important;
        border: 2px solid rgba(11, 61, 145, 0.45) !important;
        border-radius: 15px !important;
        padding: 0.6rem !important;
    }

    [data-baseweb="tab"] {
        font-family: 'Orbitron', monospace !important;
        background: rgba(11, 61, 145, 0.22) !important;
        border-radius: 10px !important;
        color: #9EC5FE !important;
        font-weight: 700 !important;
        padding: 0.85rem 1.4rem !important;
        letter-spacing: 1.8px !important;
        border: 1px solid rgba(11, 61, 145, 0.35) !important;
        transition: all 0.25s ease !important;
    }

    [data-baseweb="tab"]:hover {
        background: rgba(11, 61, 145, 0.45) !important;
        color: #ffffff !important;
    }

    [data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, rgba(252, 61, 33, 0.6), rgba(11, 61, 145, 0.6)) !important;
        color: #ffffff !important;
        border: 2px solid #FC3D21 !important;
        box-shadow: 0 0 18px rgba(252, 61, 33, 0.45) !important;
    }

    /* Dataframe container */
    [data-testid="stDataFrame"] {
        background: rgba(5, 10, 20, 0.9) !important;
        border: 2px solid rgba(11, 61, 145, 0.5) !important;
        border-radius: 14px !important;
        padding: 0.5rem !important;
    }

    .panel-frame {
        background: rgba(5, 10, 20, 0.78);
        border: 2px solid rgba(11, 61, 145, 0.42);
        border-radius: 20px;
        padding: 1.5rem;
        margin-top: 0.8rem;
    }

    .github-btn {
        color: #FC3D21 !important;
        font-family: 'Orbitron', monospace;
        font-size: 1rem;
        font-weight: 700;
        letter-spacing: 2px;
        text-decoration: none !important;
        padding: 0.8rem 2rem;
        border: 2px solid #FC3D21;
        border-radius: 10px;
        display: inline-block;
        transition: all 0.3s ease;
        background: linear-gradient(135deg, rgba(252, 61, 33, 0.12), rgba(11, 61, 145, 0.14));
    }

    .github-btn:hover {
        background: linear-gradient(135deg, rgba(252, 61, 33, 0.32), rgba(11, 61, 145, 0.32));
        box-shadow: 0 0 28px rgba(252, 61, 33, 0.6);
        transform: scale(1.03);
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        background: rgba(0, 0, 0, 0.4);
    }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #0B3D91, #FC3D21);
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


def _deterministic_rng(key_str: str) -> np.random.Generator:
    digest = hashlib.sha256(key_str.encode("utf-8")).digest()
    seed = int.from_bytes(digest[:8], "big")
    return np.random.default_rng(seed)


@st.cache_resource(show_spinner=False)
def get_weather_ml_engine():
    """Load saved Random Forest models or train lightweight models on deterministic demo data."""
    wm = WeatherModels()
    saved_dir = os.path.join(BASE_DIR, "models", "saved")
    if not wm.load_models(saved_dir):
        demo_df = generate_demo_data(days=365)
        wm.train_all_models(demo_df)
    return wm, RainPredictor(wm)


def _resolve_nasa_reference_start(target_date: date) -> date:
    """Pick a valid historical NASA POWER window matching the target date's season."""
    today = date.today()
    latest_reliable = today - timedelta(days=14)
    if date(2020, 1, 1) <= target_date <= latest_reliable:
        return target_date

    ref_year = min(today.year - 1, 2025)
    max_day = calendar.monthrange(ref_year, target_date.month)[1]
    safe_day = min(target_date.day, max_day)
    ref_date = date(ref_year, target_date.month, safe_day)
    if ref_date > latest_reliable:
        ref_year -= 1
        max_day = calendar.monthrange(ref_year, target_date.month)[1]
        ref_date = date(ref_year, target_date.month, min(target_date.day, max_day))
    return ref_date


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_nasa_power_window(location: str, ref_start_iso: str, days: int = 10):
    """Fetch daily NASA POWER atmospheric records with graceful timeout fallback."""
    profile = CITY_PROFILES[location]
    start_dt = date.fromisoformat(ref_start_iso)
    end_dt = start_dt + timedelta(days=days - 1)
    url = (
        "https://power.larc.nasa.gov/api/temporal/daily/point"
        "?parameters=T2M,T2M_MAX,T2M_MIN,RH2M,WS10M,PS,PRECTOTCORR"
        f"&community=RE&longitude={profile['lon']}&latitude={profile['lat']}"
        f"&start={start_dt.strftime('%Y%m%d')}&end={end_dt.strftime('%Y%m%d')}&format=JSON"
    )
    try:
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        payload = resp.json()
        params = payload.get("properties", {}).get("parameter", {})
        t2m = params.get("T2M", {})
        if not t2m:
            return None

        rows = []
        for idx in range(days):
            d_key = (start_dt + timedelta(days=idx)).strftime("%Y%m%d")
            temp_avg = float(params.get("T2M", {}).get(d_key, -999))
            temp_max = float(params.get("T2M_MAX", {}).get(d_key, -999))
            temp_min = float(params.get("T2M_MIN", {}).get(d_key, -999))
            rh = float(params.get("RH2M", {}).get(d_key, -999))
            ws_ms = float(params.get("WS10M", {}).get(d_key, -999))
            ps_kpa = float(params.get("PS", {}).get(d_key, -999))
            precip = float(params.get("PRECTOTCORR", {}).get(d_key, -999))

            if any(v <= -900 for v in (temp_avg, temp_max, temp_min, rh, ws_ms, ps_kpa)):
                return None

            rows.append({
                "temp_avg": temp_avg,
                "temp_high": temp_max,
                "temp_low": temp_min,
                "humidity": float(np.clip(rh, 10.0, 100.0)),
                "wind_kmh": max(2.0, ws_ms * 3.6),
                "pressure_hpa": ps_kpa * 10.0,
                "precip_mm": max(0.0, precip if precip > -900 else 0.0),
            })
        return rows
    except Exception:
        return None


def _seasonal_temp_offset(month: int) -> float:
    offsets = {
        1: -8.0, 2: -7.0, 3: -3.5, 4: 0.5,
        5: 4.5, 6: 7.5, 7: 8.5, 8: 8.0,
        9: 5.0, 10: 1.5, 11: -3.0, 12: -6.5,
    }
    return offsets.get(month, 0.0)


def _climatology_rain_prior(location: str, month: int, temp_high: float, humidity: float) -> float:
    if month in (12, 1, 2):
        prob = 0.34
    elif month in (3, 4):
        prob = 0.14
    elif month in (5, 6, 7, 8, 9):
        prob = 0.02
    else:
        prob = 0.18

    if CITY_PROFILES[location]["coastal"]:
        prob += 0.11
    if temp_high < 20.0:
        prob += 0.12
    elif temp_high < 24.0:
        prob += 0.05
    if humidity >= 75.0:
        prob += 0.12
    elif humidity >= 65.0:
        prob += 0.05
    elif humidity < 40.0:
        prob -= 0.08
    return float(np.clip(prob, 0.02, 0.92))


def get_weather_condition(temperature: float, rain_prob: float):
    """Determine weather condition icon and description."""
    if rain_prob >= 0.62:
        return "🌧️", "Rainy"
    if rain_prob >= 0.42:
        return "⛈️", "Showers Likely"
    if rain_prob >= 0.25:
        return "⛅", "Partly Cloudy"
    if temperature >= 35.0:
        return "🌤️", "Hot & Sunny"
    if temperature >= 27.0:
        return "☀️", "Sunny"
    return "🌤️", "Clear Sky"


@st.cache_data(ttl=3600, show_spinner=False)
def build_10day_forecast(location: str, target_date_iso: str):
    """Build deterministic 10-day forecast backed by NASA POWER API + ML/climatology fallback."""
    target_date = date.fromisoformat(target_date_iso)
    profile = CITY_PROFILES[location]
    ref_start = _resolve_nasa_reference_start(target_date)
    nasa_rows = fetch_nasa_power_window(location, ref_start.isoformat(), days=10)
    data_source = (
        f"NASA POWER API ({ref_start.strftime('%Y-%m-%d')} WINDOW)"
        if nasa_rows is not None
        else "DETERMINISTIC CLIMATOLOGY FALLBACK"
    )

    wm, _ = get_weather_ml_engine()
    days_out = []

    for i in range(10):
        curr_date = target_date + timedelta(days=i)
        rng = _deterministic_rng(f"{location}:{curr_date.isoformat()}")

        if nasa_rows is not None:
            row = nasa_rows[i]
            temp_avg = row["temp_avg"]
            temp_high = max(row["temp_high"], temp_avg + 1.5)
            temp_low = min(row["temp_low"], temp_avg - 1.5)
            humidity = row["humidity"]
            wind_kmh = row["wind_kmh"]
            pressure_hpa = row["pressure_hpa"]
            precip_mm = row["precip_mm"]
        else:
            season_adj = _seasonal_temp_offset(curr_date.month)
            wave = np.sin((curr_date.timetuple().tm_yday + i) * 0.35) * 1.8
            noise = float(rng.uniform(-1.2, 1.2))
            temp_avg = profile["base_temp"] + season_adj + wave + noise
            diurnal_half = 4.5 if profile["coastal"] else 6.0
            temp_high = temp_avg + diurnal_half
            temp_low = temp_avg - diurnal_half
            humidity_season = 8.0 if curr_date.month in (12, 1, 2) else (-6.0 if curr_date.month in (6, 7, 8) else 0.0)
            humidity = float(np.clip(profile["humidity"] + humidity_season + rng.uniform(-6.0, 6.0), 18.0, 95.0))
            wind_season = 3.0 if curr_date.month in (12, 1, 2, 3) else 0.0
            wind_kmh = float(np.clip(profile["wind"] + wind_season + rng.uniform(-2.5, 3.5), 4.0, 38.0))
            pressure_hpa = float(np.clip(1014.0 + (3.0 if curr_date.month in (12, 1, 2) else -3.0) + rng.uniform(-4.0, 4.0), 1002.0, 1026.0))
            precip_mm = 0.0

        # Estimate dewpoint and liquid water proxy for Random Forest rain model
        dewpoint = temp_avg - ((100.0 - humidity) / 5.0)
        liquid_water = max(0.001, (precip_mm * 0.004) + (0.012 if humidity > 75 else 0.004))
        ice_content = 0.002 if temp_avg < 18 else 0.0008
        ml_input = {
            "TEMP": temp_avg,
            "HUMIDITY": humidity,
            "DEWPOINT": dewpoint,
            "LIQUID_WATER": liquid_water,
            "ICE_CONTENT": ice_content,
            "WIND_SPEED": wind_kmh / 3.6,
            "SURFACE_PRESSURE": pressure_hpa / 10.0,
            "TOTAL_MOISTURE": liquid_water + ice_content,
            "DEW_POINT_DEPRESSION": max(0.2, temp_avg - dewpoint),
            "HUMIDITY_LIQUID_INTERACTION": humidity * liquid_water,
        }
        try:
            ml_prob = wm.predict_rain(ml_input)["probability"]
        except Exception:
            ml_prob = 0.25

        clim_prob = _climatology_rain_prior(location, curr_date.month, temp_high, humidity)
        precip_boost = min(0.45, precip_mm * 0.15) if precip_mm > 0.2 else 0.0
        rain_prob = float(np.clip(0.65 * clim_prob + 0.35 * ml_prob + precip_boost + rng.uniform(-0.03, 0.03), 0.02, 0.95))

        visibility_km = float(np.clip(12.5 - (humidity - 45.0) * 0.05 - rain_prob * 3.5, 3.5, 14.0))
        base_aqi = 68.0 if curr_date.month in (6, 7, 8) else 46.0
        if not profile["coastal"] and location in ("Cairo", "Giza"):
            base_aqi += 16.0
        aqi = float(np.clip(base_aqi - (wind_kmh - 10.0) * 0.6 + rng.uniform(-6.0, 6.0), 22.0, 150.0))

        icon, condition = get_weather_condition(temp_high, rain_prob)
        days_out.append({
            "date_obj": curr_date,
            "day_short": curr_date.strftime("%a").upper(),
            "date_label": curr_date.strftime("%b %d"),
            "temp_avg": round(temp_avg, 1),
            "temp_high": round(temp_high, 1),
            "temp_low": round(temp_low, 1),
            "feels_like": round(temp_avg + (0.04 * (humidity - 50.0)) - (wind_kmh * 0.06), 1),
            "humidity": round(humidity, 0),
            "wind_kmh": round(wind_kmh, 1),
            "visibility_km": round(visibility_km, 1),
            "pressure_hpa": round(pressure_hpa, 0),
            "rain_prob": round(rain_prob, 3),
            "aqi": round(aqi, 0),
            "icon": icon,
            "condition": condition,
        })

    return days_out, data_source


def build_hourly_projection(day_record: dict, start_hour: int):
    """Generate smooth diurnal 8-hour temperature curve anchored to the day's high/low."""
    hours_list = [(start_hour + i) % 24 for i in range(8)]
    hours_display = ["NOW"] + [f"{h:02d}:00" for h in hours_list[1:]]
    t_mid = (day_record["temp_high"] + day_record["temp_low"]) / 2.0
    t_amp = max(1.5, (day_record["temp_high"] - day_record["temp_low"]) / 2.0)

    result = []
    for label, h in zip(hours_display, hours_list):
        # Diurnal cycle peaks around 15:00 and bottoms around 04:00
        temp_h = t_mid + t_amp * np.sin((h - 9.0) * np.pi / 12.0)
        if day_record["rain_prob"] >= 0.55:
            icon, cond = "🌧️", "Rain Risk"
        elif 0 <= h < 6:
            icon, cond = "🌙", "Clear Night"
        elif 6 <= h < 8:
            icon, cond = "🌅", "Sunrise"
        elif 8 <= h < 12:
            icon, cond = "☀️", "Sunny"
        elif 12 <= h < 17:
            icon, cond = "🌤️", "Partly Cloudy"
        elif 17 <= h < 19:
            icon, cond = "🌆", "Sunset"
        else:
            icon, cond = "🌃", "Clear Night"
        result.append((label, temp_h, icon, cond))
    return result


# Initialize persistent session state ONCE
if "models_loaded" not in st.session_state:
    st.session_state.models_loaded = True
    st.session_state.selected_location = "Alexandria"
    st.session_state.prediction_date = date.today()
    st.session_state.prediction_target = None

# Resolve active location & date from widget state before rendering header & hero
active_location = st.session_state.get("selected_location", "Alexandria")
if active_location not in CITIES:
    active_location = "Alexandria"
active_date = st.session_state.get("prediction_date", date.today())
if isinstance(active_date, datetime):
    active_date = active_date.date()

forecast_days, data_source_label = build_10day_forecast(active_location, active_date.isoformat())
today_forecast = forecast_days[0]

# Header (preserved at top of page)
st.markdown(
    f"""
    <div class='space-header'>
        <div class='space-header-row'>
            <div class='nasa-logo'>🛰️ NASA WEATHER STATION</div>
            <div class='mission-meta'>
                <div class='mission-time'>MISSION TIME: {datetime.now().strftime("%Y.%m.%d - %H:%M:%S")}</div>
                <div class='mission-source'>TELEMETRY: {data_source_label}</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Location selector directly below header, matching original layout
top_col1, top_col2 = st.columns([2, 1])
with top_col1:
    location = st.selectbox(
        "Location",
        CITIES,
        key="selected_location",
        label_visibility="collapsed",
    )

if location != active_location:
    active_location = location
    forecast_days, data_source_label = build_10day_forecast(active_location, active_date.isoformat())
    today_forecast = forecast_days[0]

# Hero weather display
st.markdown(
    f"""
    <div class='hero-weather'>
        <div class='location-display'>📍 {location}</div>
        <div class='temp-massive'>{today_forecast['temp_avg']:.0f}°C</div>
        <div class='condition-text'>{today_forecast['condition'].upper()} • FEELS LIKE {today_forecast['feels_like']:.0f}°C • {active_date.strftime('%b %d, %Y').upper()}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Live Data cards
st.markdown("<div class='section-header'>⚡ LIVE DATA</div>", unsafe_allow_html=True)

stat_cols = st.columns(5)
stats = [
    ("🌡️", "TEMP", f"{today_forecast['temp_avg']:.1f}°C"),
    ("💧", "HUMIDITY", f"{today_forecast['humidity']:.0f}%"),
    ("💨", "WIND", f"{today_forecast['wind_kmh']:.0f} KM/H"),
    ("👁️", "VISIBILITY", f"{today_forecast['visibility_km']:.1f} KM"),
    ("🌊", "PRESSURE", f"{today_forecast['pressure_hpa']:.0f} hPa"),
]

for col, (icon, label, value) in zip(stat_cols, stats):
    with col:
        st.markdown(
            f"""
            <div class='data-card'>
                <div class='data-icon'>{icon}</div>
                <div class='data-label'>{label}</div>
                <div class='data-value'>{value}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# Hourly projection
st.markdown("<div class='section-header'>⏰ HOURLY PROJECTION</div>", unsafe_allow_html=True)

hourly_items = build_hourly_projection(today_forecast, datetime.now().hour)
hour_cols = st.columns(8)
for idx, (hour_lbl, temp_val, icon, cond) in enumerate(hourly_items):
    with hour_cols[idx]:
        st.markdown(
            f"""
            <div class='hour-panel'>
                <div class='hour-label'>{hour_lbl}</div>
                <div class='hour-icon'>{icon}</div>
                <div class='hour-temp'>{temp_val:.0f}°C</div>
                <div class='hour-condition'>{cond}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# Rain prediction system
st.markdown("<div class='section-header'>🔮 RAIN PREDICTION SYSTEM</div>", unsafe_allow_html=True)

pred_col1, pred_col2, pred_col3 = st.columns([1, 2, 1])
with pred_col2:
    selected_date = st.date_input(
        "Target Date",
        min_value=date.today() - timedelta(days=365 * 4),
        max_value=date.today() + timedelta(days=365),
        key="prediction_date",
    )

    if selected_date != active_date:
        active_date = selected_date
        forecast_days, data_source_label = build_10day_forecast(location, active_date.isoformat())
        today_forecast = forecast_days[0]

    st.markdown(
        f"""
        <div style='text-align: center; color: #9EC5FE; font-family: Orbitron, monospace; font-size: 1.05rem; font-weight: 700; margin: 1rem 0 1.2rem 0; letter-spacing: 1px;'>
            EXPECTED HIGH / LOW: {today_forecast['temp_high']:.1f}°C / {today_forecast['temp_low']:.1f}°C
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("🚀 INITIATE PREDICTION", width="stretch"):
        st.session_state.prediction_target = (location, active_date.isoformat())

    if st.session_state.prediction_target == (location, active_date.isoformat()):
        rain_probability = today_forecast["rain_prob"]
        will_rain = rain_probability >= 0.35

        if will_rain:
            st.markdown(
                f"""
                <div class='prediction-box' style='border-color: #FC3D21; box-shadow: 0 0 45px rgba(252, 61, 33, 0.45);'>
                    <div class='pred-icon'>☔</div>
                    <div class='pred-title' style='color: #FC3D21;'>RAIN DETECTED</div>
                    <div class='pred-confidence'>PROBABILITY: {rain_probability * 100:.1f}%</div>
                    <div class='pred-sub' style='color: #9EC5FE;'>
                        ⚠️ UMBRELLA RECOMMENDED • {location.upper()} ({active_date.strftime('%b %d, %Y')})
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""
                <div class='prediction-box' style='border-color: #3B82F6; box-shadow: 0 0 45px rgba(11, 61, 145, 0.55);'>
                    <div class='pred-icon'>☀️</div>
                    <div class='pred-title' style='color: #7EB3FF;'>CLEAR CONDITIONS</div>
                    <div class='pred-confidence'>CERTAINTY: {(1.0 - rain_probability) * 100:.1f}%</div>
                    <div class='pred-sub' style='color: #FC3D21;'>
                        ✓ OPTIMAL WEATHER • RAIN RISK {rain_probability * 100:.1f}%
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# 10-Day forecast grid
st.markdown("<div class='section-header'>📅 10-DAY FORECAST</div>", unsafe_allow_html=True)

for row_start in (0, 5):
    row_cols = st.columns(5)
    for offset in range(5):
        day_item = forecast_days[row_start + offset]
        temp_span = max(1.0, day_item["temp_high"] - day_item["temp_low"])
        percentage = min(100.0, max(25.0, (temp_span / 16.0) * 100.0))
        with row_cols[offset]:
            st.markdown(
                f"""
                <div class='forecast-panel'>
                    <div class='forecast-day'>{day_item['day_short']}</div>
                    <div class='forecast-date'>{day_item['date_label']}</div>
                    <div style='font-size: 2.8rem; text-align: center; margin: 0.7rem 0;'>{day_item['icon']}</div>
                    <div class='forecast-temp'>{day_item['temp_high']:.0f}° / {day_item['temp_low']:.0f}°</div>
                    <div class='forecast-rain'>Rain: {day_item['rain_prob'] * 100:.0f}% • {day_item['condition']}</div>
                    <div style='background: rgba(11, 61, 145, 0.25); border-radius: 10px; padding: 2px;'>
                        <div class='forecast-bar' style='width: {percentage:.0f}%;'></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    if row_start == 0:
        st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# Analytics tabs
st.markdown("<div style='margin-top: 2.5rem;'></div>", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📊 ANALYTICS", "🌡️ TEMPERATURE", "💨 WIND DATA"])

with tab1:
    forecast_df = pd.DataFrame(
        [
            {
                "Day": d["day_short"],
                "Date": d["date_label"],
                "Condition": d["condition"],
                "High (°C)": round(d["temp_high"], 1),
                "Low (°C)": round(d["temp_low"], 1),
                "Humidity (%)": int(d["humidity"]),
                "Wind (km/h)": round(d["wind_kmh"], 1),
                "Rain (%)": round(d["rain_prob"] * 100.0, 1),
            }
            for d in forecast_days[:7]
        ]
    )
    st.dataframe(forecast_df, width="stretch", hide_index=True)

with tab2:
    dates_7 = [d["date_obj"] for d in forecast_days[:7]]
    lows_7 = [d["temp_low"] for d in forecast_days[:7]]
    highs_7 = [d["temp_high"] for d in forecast_days[:7]]

    fig_temp = go.Figure()
    fig_temp.add_trace(
        go.Scatter(
            x=dates_7,
            y=lows_7,
            mode="lines+markers",
            name="Low (°C)",
            line=dict(color="#4C8DFF", width=3.5),
            marker=dict(size=10, symbol="circle", color="#4C8DFF"),
            hovertemplate="%{x|%b %d}: %{y:.1f}°C<extra>Low</extra>",
        )
    )
    fig_temp.add_trace(
        go.Scatter(
            x=dates_7,
            y=highs_7,
            mode="lines+markers",
            name="High (°C)",
            line=dict(color="#FC3D21", width=3.5),
            marker=dict(size=10, symbol="circle", color="#FC3D21"),
            fill="tonexty",
            fillcolor="rgba(252, 61, 33, 0.16)",
            hovertemplate="%{x|%b %d}: %{y:.1f}°C<extra>High</extra>",
        )
    )
    fig_temp.update_layout(
        plot_bgcolor="rgba(5, 10, 20, 0.75)",
        paper_bgcolor="rgba(0, 0, 0, 0)",
        font=dict(color="#FFFFFF", size=13, family="Orbitron"),
        xaxis=dict(
            gridcolor="rgba(76, 141, 255, 0.18)",
            title=dict(text="Date", font=dict(color="#9EC5FE")),
            tickfont=dict(color="#D6E4FF"),
        ),
        yaxis=dict(
            gridcolor="rgba(76, 141, 255, 0.18)",
            title=dict(text="Temperature (°C)", font=dict(color="#9EC5FE")),
            tickfont=dict(color="#D6E4FF"),
        ),
        height=420,
        margin=dict(l=40, r=20, t=25, b=40),
        legend=dict(
            bgcolor="rgba(5, 10, 20, 0.85)",
            bordercolor="#0B3D91",
            borderwidth=2,
            font=dict(color="#FFFFFF"),
        ),
    )
    st.plotly_chart(fig_temp, width="stretch")

with tab3:
    wind_col, aqi_col = st.columns(2)

    with wind_col:
        fig_wind = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=today_forecast["wind_kmh"],
                number={"suffix": " km/h", "font": {"color": "#FFFFFF", "size": 34, "family": "Orbitron"}},
                domain={"x": [0, 1], "y": [0, 1]},
                title={"text": "WIND SPEED (KM/H)", "font": {"color": "#9EC5FE", "size": 16, "family": "Orbitron"}},
                gauge={
                    "axis": {"range": [0, 50], "tickcolor": "#9EC5FE", "tickfont": {"color": "#D6E4FF"}},
                    "bar": {"color": "#FC3D21", "thickness": 0.78},
                    "bgcolor": "rgba(11, 61, 145, 0.14)",
                    "borderwidth": 2,
                    "bordercolor": "#0B3D91",
                    "steps": [
                        {"range": [0, 15], "color": "rgba(76, 175, 80, 0.22)"},
                        {"range": [15, 30], "color": "rgba(255, 193, 7, 0.22)"},
                        {"range": [30, 50], "color": "rgba(252, 61, 33, 0.30)"},
                    ],
                    "threshold": {
                        "line": {"color": "#FC3D21", "width": 4},
                        "thickness": 0.8,
                        "value": 25,
                    },
                },
            )
        )
        fig_wind.update_layout(
            paper_bgcolor="rgba(0, 0, 0, 0)",
            font=dict(color="#FFFFFF", family="Orbitron"),
            height=340,
            margin=dict(l=25, r=25, t=55, b=20),
        )
        st.plotly_chart(fig_wind, width="stretch")

    with aqi_col:
        fig_aqi = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=today_forecast["aqi"],
                number={"font": {"color": "#FFFFFF", "size": 36, "family": "Orbitron"}},
                domain={"x": [0, 1], "y": [0, 1]},
                title={"text": "AIR QUALITY INDEX", "font": {"color": "#9EC5FE", "size": 16, "family": "Orbitron"}},
                gauge={
                    "axis": {"range": [0, 200], "tickcolor": "#9EC5FE", "tickfont": {"color": "#D6E4FF"}},
                    "bar": {"color": "#4CAF50", "thickness": 0.78},
                    "bgcolor": "rgba(11, 61, 145, 0.14)",
                    "borderwidth": 2,
                    "bordercolor": "#0B3D91",
                    "steps": [
                        {"range": [0, 50], "color": "rgba(76, 175, 80, 0.22)"},
                        {"range": [50, 100], "color": "rgba(255, 193, 7, 0.22)"},
                        {"range": [100, 200], "color": "rgba(252, 61, 33, 0.30)"},
                    ],
                    "threshold": {
                        "line": {"color": "#FC3D21", "width": 4},
                        "thickness": 0.8,
                        "value": 100,
                    },
                },
            )
        )
        fig_aqi.update_layout(
            paper_bgcolor="rgba(0, 0, 0, 0)",
            font=dict(color="#FFFFFF", family="Orbitron"),
            height=340,
            margin=dict(l=25, r=25, t=55, b=20),
        )
        st.plotly_chart(fig_aqi, width="stretch")

# Footer with GitHub link
st.markdown("<div style='margin-top: 3rem;'></div>", unsafe_allow_html=True)
st.markdown(
    """
    <div style='background: rgba(5, 10, 20, 0.85); border: 2px solid rgba(11, 61, 145, 0.45); border-radius: 20px; padding: 2rem; text-align: center;'>
        <div style='font-family: Orbitron, monospace; font-size: 1.45rem; color: #FC3D21; font-weight: 700; letter-spacing: 3px; margin-bottom: 0.75rem;'>
            🛰️ NASA WEATHER STATION
        </div>
        <div style='color: #9EC5FE; font-family: Orbitron, monospace; font-size: 0.95rem; font-weight: 600; letter-spacing: 2px; margin-bottom: 1rem;'>
            POWERED BY NASA CLIMATE DATA & MACHINE LEARNING
        </div>
        <div style='color: rgba(255, 255, 255, 0.7); font-size: 0.9rem; margin-top: 1.2rem; padding-top: 1rem; border-top: 1px solid rgba(11, 61, 145, 0.35);'>
            DATA SOURCES: NASA POWER API • MERRA-2 | MODELS: RANDOM FOREST • CLIMATOLOGY FALLBACK
        </div>
        <div style='margin-top: 1.4rem;'>
            <a class='github-btn' href='https://github.com/Ahmed-Esso/WillItRain-Youthify' target='_blank'>
                VIEW ON GITHUB
            </a>
        </div>
        <div style='color: rgba(252, 61, 33, 0.85); font-size: 0.85rem; margin-top: 1.3rem; font-weight: 700; letter-spacing: 1px;'>
            NASA SPACE APPS CHALLENGE 2025 • YOUTHIFY TEAM
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
