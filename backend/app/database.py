from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Use SQLite for development - easier to set up
# For production with MySQL, change the DATABASE_URL below
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./weatherwise.db")

# For MySQL use:
# DATABASE_URL = "mysql+pymysql://username:password@localhost/weatherwise"

engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database tables"""
    from app.models import User, SearchHistory, FavoriteCity, WeatherAlert, UserPreference
    Base.metadata.create_all(bind=engine)

