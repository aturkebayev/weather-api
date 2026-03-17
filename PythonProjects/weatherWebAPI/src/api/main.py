"""
FastAPI Weather API v1.0
Запуск: uvicorn src.api.main:app --reload
Docs: http://localhost:8000/docs
"""
from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
import uvicorn
from typing import List

# Локальные импорты
from .models import WeatherRequest, WeatherResponse, HistoryResponse, HealthResponse
from .deps import verify_api_key
from ..weather import WeatherAPI  # Импорт вашего класса
from ..db.database import get_db, WeatherRecord
from ..db.database import engine  # Для создания таблиц

# Создать app
app = FastAPI(
    title="Weather API 🚀",
    description="REST API для проверки погоды + история",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

weather_client = WeatherAPI(os.getenv("OPENWEATHER_API_KEY", "demo"))

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Проверка работоспособности сервиса."""
    return HealthResponse()

@app.get("/weather/{city}", response_model=WeatherResponse)
async def get_weather(
    city: str,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """
    Получить текущую погоду для города.
    
    **Заголовок X-API-Key обязателен!**
    """
    # Получаем погоду
    weather_data = weather_client.get_weather(city)
    
    if not weather_data:
        raise HTTPException(404, f"Погода для {city} не найдена")
    
    # Сохраняем в БД
    record = WeatherRecord(**weather_data, timestamp=datetime.now())
    db.add(record)
    db.commit()
    db.refresh(record)
    
    return WeatherResponse(**weather_data)

@app.post("/weather", response_model=WeatherResponse)
async def post_weather(
    request: WeatherRequest,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """POST запрос погоды (альтернатива GET)."""
    return await get_weather(request.city, db, api_key)

@app.get("/history", response_model=List[HistoryResponse])
async def get_history(
    limit: int = Query(5, ge=1, le=50),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """История последних запросов."""
    records = db.query(WeatherRecord).order_by(WeatherRecord.timestamp.desc()).limit(limit).all()
    return [
        HistoryResponse(
            id=r.id,
            city=r.city,
            temp=r.temp,
            timestamp=r.timestamp.isoformat()
        )
        for r in records
    ]

@app.get("/history/{city}", response_model=List[HistoryResponse])
async def get_city_history(
    city: str,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """История по конкретному городу."""
    records = (
        db.query(WeatherRecord)
        .filter(WeatherRecord.city.ilike(f"%{city}%"))
        .order_by(WeatherRecord.timestamp.desc())
        .limit(10)
        .all()
    )
    return [
        HistoryResponse(
            id=r.id,
            city=r.city,
            temp=r.temp,
            timestamp=r.timestamp.isoformat()
        )
        for r in records
    ]

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)