"""Configuration for NASA MERRA-2 to Snowflake Dagster ETL jobs."""

import os


def _get_setting(key: str, default: str = "") -> str:
    """Read credential from environment variables first, with optional Streamlit secrets fallback."""
    value = os.getenv(key)
    if value:
        return value
    try:
        import streamlit as st

        secret_val = st.secrets.get(key)
        if secret_val:
            return str(secret_val)
    except Exception:
        pass
    return default


SNOWFLAKE_CONFIG = {
    "account": _get_setting("SNOWFLAKE_ACCOUNT"),
    "user": _get_setting("SNOWFLAKE_USER"),
    "password": _get_setting("SNOWFLAKE_PASSWORD"),
    "authenticator": _get_setting("SNOWFLAKE_AUTHENTICATOR", "snowflake"),
    "role": _get_setting("SNOWFLAKE_ROLE", "ACCOUNTADMIN"),
    "warehouse": _get_setting("SNOWFLAKE_WAREHOUSE", "NASA_WH"),
    "database": _get_setting("SNOWFLAKE_DATABASE", "NASA_DB"),
    "schema": _get_setting("SNOWFLAKE_SCHEMA", "PUBLIC"),
}

# Alexandria Bounding Box (lon_min, lat_min, lon_max, lat_max)
ALEX_BOUNDING_BOX = (29.5, 30.8, 31.5, 31.3)

# MERRA-2 Variable to Dataset mapping
VARIABLE_TO_DATASET = {
    # Core Weather
    "T2M": "M2I1NXASM",
    "QV2M": "M2I1NXASM",
    "T2MDEW": "M2I1NXASM",
    # Wind & Pressure
    "U10M": "M2I1NXASM",
    "V10M": "M2I1NXASM",
    "PS": "M2I1NXASM",
    "SLP": "M2I1NXASM",
    # Advanced Moisture
    "T2MWET": "M2I1NXASM",
    "TQI": "M2I1NXASM",
    "TQL": "M2I1NXASM",
    # Dynamics & Boundary
    "OMEGA500": "M2I3NVASM",
    "OMEGA": "M2I3NVASM",
    "DISPH": "M2T1NXFLX",
    "PBLH": "M2T1NXFLX",
    "TO3": "M2T1NXCHM",
    "O3": "M2T1NXCHM",
}

# Thermal Variables (for Kelvin to Celsius conversion)
THERMAL_VARS = {"T2M", "T2MDEW", "T2MWET"}
