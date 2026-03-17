"""
SQLite база данных для хранения истории запросов.
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from dotenv import load_dotenv
import os

load_dotenv()

# База данных
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///weather.db")
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class WeatherRecord(Base):
    __tablename__ = "weather_records"
    
    id = Column(Integer, primary_key=True, index=True)
    city = Column(String, index=True)
    temp = Column(Float)
    description = Column(String)
    humidity = Column(Integer)
    pressure = Column(Integer)
    timestamp = Column(DateTime)

# Создать таблицы
Base.metadata.create_all(bind=engine)

def get_db():
    """Зависимость для получения сессии БД."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()