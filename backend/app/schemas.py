from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

# Auth Schemas
class UserCreate(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    password: str
    remember_me: bool = False

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    user_id: Optional[int] = None

# Weather Schemas
class CurrentWeather(BaseModel):
    city: str
    country: str
    temperature: float
    feels_like: float
    temp_min: float
    temp_max: float
    humidity: int
    pressure: int
    wind_speed: float
    wind_deg: int
    visibility: int
    description: str
    icon: str
    sunrise: int
    sunset: int
    clouds: int
    dt: int
    timezone: Optional[int] = None  # Timezone offset in seconds from UTC

class ForecastDay(BaseModel):
    dt: int
    day: str
    temp_min: float
    temp_max: float
    humidity: int
    description: str
    icon: str
    pop: float  # Probability of precipitation
    wind_speed: float

class HourlyWeather(BaseModel):
    dt: int
    time: str
    temp: float
    humidity: int
    description: str
    icon: str
    pop: float
    wind_speed: float

class AirQuality(BaseModel):
    aqi: int
    pm2_5: float
    pm10: float
    co: float
    no2: float
    o3: float
    so2: float

class WeatherResponse(BaseModel):
    current: CurrentWeather
    forecast: List[ForecastDay]
    hourly: List[HourlyWeather]
    air_quality: Optional[AirQuality] = None

# User Schemas
class ProfileUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None

class PasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=6)

# Favorites Schemas
class FavoriteCityCreate(BaseModel):
    city: str
    country: Optional[str] = None

class FavoriteCityResponse(BaseModel):
    id: int
    city: str
    country: Optional[str]
    added_at: datetime
    
    class Config:
        from_attributes = True

# Search History Schemas
class SearchHistoryResponse(BaseModel):
    id: int
    city: str
    country: Optional[str]
    searched_at: datetime
    
    class Config:
        from_attributes = True

# Alert Schemas
class WeatherAlertResponse(BaseModel):
    id: int
    alert_type: str
    message: str
    city: Optional[str]
    created_at: datetime
    is_read: bool
    
    class Config:
        from_attributes = True

# Recommendations Schemas
class WeatherRecommendation(BaseModel):
    clothing: List[str]
    food: List[str]
    travel: List[str]
    general: List[str]

