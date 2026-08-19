# Forecasting Plugin — Apache Superset

## Use Case 3: Forecasting Plugin on Temporal Data
Built for e-zest Solutions as a proof-of-concept demo.

## What it does
- Loads any time-series dataset
- Forecasts next 90 days using Facebook Prophet
- Displays historical + forecast chart with confidence interval
- Generates business insight summary
- Exposes a REST API endpoint for Superset integration

## Tech Stack
- Python, Prophet, FastAPI, Plotly, Pandas

## Project Structure
- `forecast.py` — Core Prophet forecasting logic
- `main.py` — FastAPI /forecast endpoint
- `genai_summary.py` — Business insight generator
- `app.py` — Combined dashboard demo
- `requirements.txt` — All dependencies
- `train.csv` — Superstore sales dataset (Kaggle)

## How to Run
```bash
pip install -r requirements.txt
python app.py
```

## API Endpoint
```bash
uvicorn main:app --reload --port 8080
# Test at http://127.0.0.1:8080/docs
```