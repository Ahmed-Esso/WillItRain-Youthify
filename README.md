# NASA Weather Station (Will It Rain?)

NASA Space Apps Challenge 2025 project by Team Youthify combining a NASA MERRA-2 Dagster and Snowflake data pipeline (`main` branch) with a live space-themed Streamlit forecasting application (`master` branch).

**Live App (Streamlit Cloud):** [willitrain-youthify.streamlit.app](https://willitrain-youthify.streamlit.app)

## Repository Branches

| Branch | Purpose | Key Contents |
| :--- | :--- | :--- |
| `main` (default) | NASA MERRA-2 Dagster + Snowflake ETL pipeline and research notebooks | `nasa_snowflake/`, `config.py`, `dagster_cloud.yaml`, `pyproject.toml`, `NASA_ALL_MODELS_MERGED.ipynb`, `Visualization_modifier.ipynb`, docs |
| `master` | Live Streamlit Cloud web application | `app.py`, `.streamlit/config.toml`, `models/`, `utils/`, `requirements.txt`, `test_app.py` |

Streamlit Cloud deploys directly from the `master` branch (`app.py`).

## System Architecture

```
NASA GES DISC / POWER API -> Dagster Cloud (main) -> Snowflake -> Streamlit App (master)
```

1. **NASA Data Ingestion (`main`):** Dagster jobs in `nasa_snowflake/` query NASA GES DISC MERRA-2 granules via `earthaccess` and `xarray`, aggregate daily atmospheric variables (`T2M`, `T2MDEW`, `T2MWET`, `TQL`, `TQI`, `OMEGA500`, wind speed) for Alexandria, and load results into Snowflake tables.
2. **Model Exploration (`main`):** `NASA_ALL_MODELS_MERGED.ipynb` and `Visualization_modifier.ipynb` contain the feature engineering, Random Forest models, and visualization experiments.
3. **Interactive Application (`master`):** `app.py` queries the NASA POWER Daily API for 8 Egyptian cities (Alexandria, Cairo, Giza, Luxor, Aswan, Port Said, Suez, Mansoura), combines atmospheric readings with Random Forest rain predictions, and falls back deterministically to seasonal Egypt climatology when external endpoints or credentials are unavailable.

## Running the Live Web App (`master` branch)

```bash
git clone https://github.com/Ahmed-Esso/WillItRain-Youthify.git
cd WillItRain-Youthify
git checkout master

pip install -r requirements.txt
python test_app.py
streamlit run app.py
```

## Running the ETL Pipeline (`main` branch)

```bash
git clone https://github.com/Ahmed-Esso/WillItRain-Youthify.git
cd WillItRain-Youthify

pip install -e .
```

Set the required Snowflake and NASA Earthdata credentials via environment variables:

```bash
SNOWFLAKE_ACCOUNT=<your_account>
SNOWFLAKE_USER=<your_user>
SNOWFLAKE_PASSWORD=<your_password>
SNOWFLAKE_WAREHOUSE=NASA_WH
SNOWFLAKE_DATABASE=NASA_DB
SNOWFLAKE_SCHEMA=PUBLIC
SNOWFLAKE_ROLE=ACCOUNTADMIN
EARTHDATA_USERNAME=<your_earthdata_user>
EARTHDATA_PASSWORD=<your_earthdata_password>
```

## Project Structure (`main` branch)

```
WillItRain-Youthify/
├── nasa_snowflake/
│   ├── __init__.py                  # Dagster Definitions auto-discovery
│   ├── alexandria_jobs.py           # TQL, TQI, T2MWET, T2MDEW daily ETL jobs
│   ├── omega500_job.py              # OMEGA500 vertical velocity ETL job
│   └── wind_speed_job.py            # Wind speed ETL job
├── config.py                        # Snowflake config (env vars + secrets fallback) and MERRA-2 mappings
├── dagster_cloud.yaml               # Dagster Cloud code location definition
├── pyproject.toml                   # Pipeline package metadata and dependencies
├── requirements.txt                 # Notebook and analysis dependencies
├── NASA_ALL_MODELS_MERGED.ipynb     # Weather ML model training notebook
├── Visualization_modifier.ipynb     # Plotly visualization prototypes
├── Project Documentation.pdf        # Challenge documentation
└── will it rain Presentation.pptx   # NASA Space Apps slide deck
```

## Application Screenshots

<img width="1920" height="1080" alt="NASA Weather Station Hero View" src="https://github.com/user-attachments/assets/178a4842-58ba-421c-9699-65d7d445570e" />

<img width="1920" height="1080" alt="Rain Prediction View" src="https://github.com/user-attachments/assets/c3556b7b-8a54-449e-afa7-ad29e8c4a0e5" />

<img width="1920" height="1080" alt="10-Day Forecast Grid" src="https://github.com/user-attachments/assets/a4482cdc-694c-48dc-b9f8-c1b0d2f74d8e" />

<img width="1920" height="1080" alt="Analytics Dashboard" src="https://github.com/user-attachments/assets/4c8da064-db70-4b3b-9b76-094b52be23bf" />

## Team Youthify

Developed for the NASA Space Apps Challenge 2025:

- **[@Ahmed-Esso](https://github.com/Ahmed-Esso)** (Team Leader) | [LinkedIn](https://www.linkedin.com/in/-ahmed-essam-/)
- **[@Mayar-hany-2005](https://github.com/Mayar-hany-2005)** | [LinkedIn](https://www.linkedin.com/in/mayar-h-139a2a2a6)
- **[@AZAM-56](https://github.com/AZAM-56)** | [LinkedIn](https://www.linkedin.com/in/ahmed-ehab-3081962a4/)
- **[@ZiadAbdeen](https://github.com/ZiadAbdeen)** | [LinkedIn](https://www.linkedin.com/in/ziad-abdeen-kamal-a138a0356/)
