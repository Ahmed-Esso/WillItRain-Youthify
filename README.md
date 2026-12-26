# NASA Weather Station (Will It Rain?)

Space-themed weather forecasting and rain-risk application built for the NASA Space Apps Challenge 2025 by Team Youthify.

**Live App (Streamlit Cloud):** [willitrain-youthify.streamlit.app](https://willitrain-youthify.streamlit.app)

## Repository Branches

This repository uses two dedicated branches:

| Branch | Purpose | Key Contents |
| :--- | :--- | :--- |
| `master` | Live Streamlit Cloud web application | `app.py`, `.streamlit/config.toml`, `models/`, `utils/`, `requirements.txt`, `test_app.py` |
| `main` | NASA MERRA-2 Dagster and Snowflake ETL pipeline | `nasa_snowflake/`, `config.py`, `dagster_cloud.yaml`, `pyproject.toml`, notebooks, slides |

Streamlit Cloud deploys directly from the `master` branch (`app.py`).

## Core Capabilities

- **NASA POWER + ML Forecasting:** Queries the NASA POWER Daily API (`T2M`, `T2M_MAX`, `T2M_MIN`, `RH2M`, `WS10M`, `PS`, `PRECTOTCORR`) for the selected Egyptian city's coordinates and seasonal window, paired with a Random Forest rain classifier (`models/weather_models.py`).
- **Deterministic Offline Fallback:** Automatically switches to a deterministic, city- and season-calibrated Egypt climatology generator when external NASA POWER endpoints or Snowflake credentials are unavailable.
- **8 Supported Egyptian Cities:** Alexandria, Cairo, Giza, Luxor, Aswan, Port Said, Suez, and Mansoura.
- **Mission Control Dashboard:** Hero weather readout, 5 live atmospheric KPI cards, 8-hour diurnal projection, target-date rain prediction panel, 10-day forecast grid, and interactive Analytics, Temperature, and Wind/AQI tabs.

## Data Architecture

```
NASA GES DISC / POWER API -> Dagster Cloud (main) -> Snowflake -> Streamlit App (master)
```

1. **Ingestion (`main` branch):** `nasa_snowflake/` defines Dagster jobs extracting NASA MERRA-2 variables (`T2M`, `T2MDEW`, `T2MWET`, `TQL`, `TQI`, `OMEGA500`, wind speed) for Alexandria and loading daily aggregations into Snowflake.
2. **Application (`master` branch):** `app.py` serves live NASA POWER observations and Random Forest rain predictions with full offline climatology fallback.

## Running Locally

```bash
git clone https://github.com/Ahmed-Esso/WillItRain-Youthify.git
cd WillItRain-Youthify
git checkout master

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
python test_app.py
streamlit run app.py
```

The app runs at `http://localhost:8501`.

## Project Structure (`master` branch)

```
WillItRain-Youthify/
├── .streamlit/
│   └── config.toml          # Dark NASA theme configuration
├── models/
│   ├── weather_models.py    # 6 Random Forest weather models
│   └── rain_predictor.py    # Rain prediction wrapper with rule-based fallback
├── utils/
│   ├── data_loader.py       # Demo, CSV, and optional Snowflake loaders
│   └── visualizations.py    # Reusable Plotly chart builders
├── notebooks/
│   ├── NASA_ALL_MODELS_MERGED.ipynb
│   └── Visualization_modifier.ipynb
├── app.py                   # Main Streamlit application
├── requirements.txt         # Streamlit Cloud dependencies
├── train_models.py          # Optional model training script
└── test_app.py              # Component verification script
```

## Optional Snowflake Configuration

The Streamlit app runs with zero secrets required. To connect the optional Snowflake loader in `utils/data_loader.py`, set the following environment variables or Streamlit Cloud secrets:

```toml
SNOWFLAKE_ACCOUNT = "your_account"
SNOWFLAKE_USER = "your_user"
SNOWFLAKE_PASSWORD = "your_password"
SNOWFLAKE_WAREHOUSE = "NASA_WH"
SNOWFLAKE_DATABASE = "NASA_DB"
SNOWFLAKE_SCHEMA = "PUBLIC"
SNOWFLAKE_ROLE = "ACCOUNTADMIN"
```

## Team Youthify

Developed for the NASA Space Apps Challenge 2025:

- **[@Ahmed-Esso](https://github.com/Ahmed-Esso)** (Team Leader) | [LinkedIn](https://www.linkedin.com/in/-ahmed-essam-/)
- **[@Mayar-hany-2005](https://github.com/Mayar-hany-2005)** | [LinkedIn](https://www.linkedin.com/in/mayar-h-139a2a2a6)
- **[@AZAM-56](https://github.com/AZAM-56)** | [LinkedIn](https://www.linkedin.com/in/ahmed-ehab-3081962a4/)
- **[@ZiadAbdeen](https://github.com/ZiadAbdeen)** | [LinkedIn](https://www.linkedin.com/in/ziad-abdeen-kamal-a138a0356/)

## License

Licensed under the MIT License. See [LICENSE](LICENSE) for details.
