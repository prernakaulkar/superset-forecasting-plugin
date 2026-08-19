@echo off
echo Starting Forecasting Plugin Demo...

echo Step 1: Starting Docker Superset container...
docker start superset
timeout /t 15 /nobreak

echo Step 2: Copying dataset...
docker cp D:\forecasting_plugin\train.csv superset:/tmp/train.csv

echo Step 3: Creating database...
docker exec superset python3 -c "import pandas as pd; import sqlite3; df = pd.read_csv('/tmp/train.csv'); df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True); df['Order Date'] = df['Order Date'].dt.strftime('%%Y-%%m-%%d'); conn = sqlite3.connect('/tmp/superstore.db'); df.to_sql('sales', conn, if_exists='replace', index=False); conn.close(); print('Database ready!')"

echo Step 4: Starting FastAPI server...
cd D:\forecasting_plugin
start cmd /k "cd D:\forecasting_plugin && venv\Scripts\activate && uvicorn main:app --reload --port 8080"

echo Step 5: Opening Superset in browser...
timeout /t 5 /nobreak
start http://localhost:8088

echo.
echo ✅ Everything is running!
echo Superset: http://localhost:8088
echo FastAPI:  http://localhost:8080/docs
echo Login: admin / admin
pause