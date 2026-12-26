"""
Verification script for NASA Weather Station components (imports, data loader, models, visualizations).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_imports():
    """Verify core runtime packages import cleanly."""
    import numpy
    import pandas
    import plotly
    import requests
    import sklearn
    import streamlit

    assert all([streamlit, pandas, numpy, sklearn, plotly, requests])
    print("[PASS] Core packages imported")
    return True


def test_data_loader():
    """Verify synthetic weather generator and feature preparation (pandas 2/3 safe)."""
    from utils.data_loader import generate_demo_data, prepare_features

    df = generate_demo_data(days=30)
    assert len(df) == 30
    df_feat = prepare_features(df)
    assert "TOTAL_MOISTURE" in df_feat.columns
    assert not df_feat.select_dtypes(include="number").isna().any().any()
    print(f"[PASS] Data loader generated and prepared {len(df_feat)} records")
    return True


def test_models():
    """Verify WeatherModels training/inference and RainPredictor fallback."""
    from models.rain_predictor import RainPredictor
    from models.weather_models import WeatherModels
    from utils.data_loader import generate_demo_data

    df = generate_demo_data(days=60)
    wm = WeatherModels()
    assert wm.load_models("models/saved_nonexistent") is False
    assert wm.is_trained is False

    wm.train_all_models(df)
    assert wm.is_trained is True

    sample = {
        "TEMP": 20.0,
        "HUMIDITY": 78.0,
        "DEWPOINT": 16.0,
        "LIQUID_WATER": 0.012,
        "ICE_CONTENT": 0.002,
        "WIND_SPEED": 4.2,
        "SURFACE_PRESSURE": 101.4,
        "TOTAL_MOISTURE": 0.014,
        "DEW_POINT_DEPRESSION": 4.0,
        "HUMIDITY_LIQUID_INTERACTION": 0.936,
    }
    res = wm.predict_rain(sample)
    assert 0.0 <= res["probability"] <= 1.0

    rp_fallback = RainPredictor(None)
    fb = rp_fallback.predict({"temp": 18.0, "humidity": 82.0, "dewpoint": 16.5, "liquid_water": 0.012, "ice_content": 0.002, "wind_speed": 8.0})
    assert 0.0 <= fb["probability"] <= 1.0
    print("[PASS] WeatherModels and RainPredictor verified")
    return True


def test_visualizations():
    """Verify Plotly visualization helpers build figures cleanly."""
    from utils.data_loader import generate_demo_data
    from utils.visualizations import (
        create_correlation_heatmap,
        create_temperature_chart,
        create_weather_gauge,
    )

    df = generate_demo_data(days=14)
    assert create_temperature_chart(df, days=7) is not None
    assert create_weather_gauge(55, "Humidity") is not None
    assert create_correlation_heatmap(df) is not None
    print("[PASS] Visualization helpers verified")
    return True


def main():
    tests = [test_imports, test_data_loader, test_models, test_visualizations]
    passed = 0
    for fn in tests:
        try:
            if fn():
                passed += 1
        except Exception as exc:
            print(f"[FAIL] {fn.__name__}: {exc}")

    print(f"Summary: {passed}/{len(tests)} passed")
    return passed == len(tests)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
