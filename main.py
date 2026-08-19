from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import pandas as pd
from prophet import Prophet
from genai_summary import get_forecast_summary
import shutil
import os

app = FastAPI(title="Forecasting Plugin API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="."), name="static")

@app.get("/plugin")
def plugin_ui():
    return FileResponse("plugin_ui.html")

class ForecastRequest(BaseModel):
    filepath: str
    date_column: str
    value_column: str
    periods: int = 90

@app.post("/forecast")
def forecast(request: ForecastRequest):
    
    df = pd.read_csv(request.filepath)
    df[request.date_column] = pd.to_datetime(df[request.date_column], dayfirst=True)
    df = df.groupby(request.date_column)[request.value_column].sum().reset_index()
    df.columns = ['ds', 'y']
    
    model = Prophet(yearly_seasonality=True, weekly_seasonality=True)
    model.fit(df)
    
    future = model.make_future_dataframe(periods=request.periods)
    forecast_df = model.predict(future)
    
    result = forecast_df[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(request.periods)
    result['ds'] = result['ds'].astype(str)
    
    return {
        "status": "success",
        "periods": request.periods,
        "forecast": result.to_dict(orient="records")
    }

@app.post("/forecast_file")
async def forecast_file(
    file: UploadFile = File(...),
    date_column: str = Form(...),
    value_column: str = Form(...),
    periods: int = Form(90)
):
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    
    result = forecast(ForecastRequest(
        filepath=temp_path,
        date_column=date_column,
        value_column=value_column,
        periods=periods
    ))
    
    # Get real GenAI summary
    forecast_df = pd.DataFrame(result['forecast'])
    forecast_df['ds'] = pd.to_datetime(forecast_df['ds'])
    summary = get_forecast_summary(forecast_df, value_column=value_column, periods=periods)
    
    os.remove(temp_path)
    
    result['genai_summary'] = summary
    return result

@app.get("/")
def root():
    return {"message": "Forecasting Plugin API is running"}