"""
Pydantic модели для валидации запросов/ответов.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class WeatherRequest(BaseModel):
    """Запрос погоды."""
    city: str = Field(..., min_length=2, max_length=50)

class WeatherResponse(BaseModel):
    """Ответ с погодой."""
    city: str
    temp: float = Field(..., description="Температура °C")
    description: str
    humidity: int = Field(ge=0, le=100)
    pressure: int

class HistoryResponse(BaseModel):
    """Элемент истории."""
    id: int
    city: str
    temp: float
    timestamp: str

class HealthResponse(BaseModel):
    """Здоровье сервиса."""
    status: str = "healthy"
    version: str = "1.0.0"