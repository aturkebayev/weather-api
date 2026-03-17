"""
Зависимости: проверка API ключа.
"""
from fastapi import Header, HTTPException, status
from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("API_KEY", "testkey")

async def verify_api_key(x_api_key: str = Header(None)):
    """Проверяет API ключ из заголовка X-API-Key."""
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный API ключ",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return x_api_key