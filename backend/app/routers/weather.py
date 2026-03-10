from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import json

from app.database import get_db
from app.models import User, SearchHistory, WeatherAlert
from app.schemas import (
    CurrentWeather, ForecastDay, HourlyWeather, 
    AirQuality, WeatherResponse, WeatherRecommendation
)
from app.auth.auth import get_current_user
from app.services.weather_service import get_weather_service

router = APIRouter(prefix="/api/weather", tags=["Weather"])

def get_day_name(timestamp: int) -> str:
    dt = datetime.fromtimestamp(timestamp)
    days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    return days[dt.weekday()]

def get_time_from_timestamp(timestamp: int) -> str:
    dt = datetime.fromtimestamp(timestamp)
    return dt.strftime("%H:%M")

@router.get("/current", response_model=CurrentWeather)
async def get_current_weather(
    city: str = Query(..., description="City name"),
    db: Session = Depends(get_db)
):
    weather_service = get_weather_service()
    data = await weather_service.get_current_weather(city)
    
    if not data:
        raise HTTPException(status_code=404, detail="City not found")
    
    return CurrentWeather(
        city=data["name"],
        country=data["sys"]["country"],
        temperature=data["main"]["temp"],
        feels_like=data["main"]["feels_like"],
        temp_min=data["main"]["temp_min"],
        temp_max=data["main"]["temp_max"],
        humidity=data["main"]["humidity"],
        pressure=data["main"]["pressure"],
        wind_speed=data["wind"]["speed"],
        wind_deg=data["wind"]["deg"],
        visibility=data["visibility"],
        description=data["weather"][0]["description"],
        icon=data["weather"][0]["icon"],
        sunrise=data["sys"]["sunrise"],
        sunset=data["sys"]["sunset"],
        clouds=data["clouds"]["all"],
        dt=data["dt"],
        timezone=data.get("timezone")
    )

@router.get("/forecast", response_model=WeatherResponse)
async def get_forecast(
    city: str = Query(..., description="City name"),
    days: int = Query(10, ge=1, le=16, description="Number of days"),
    db: Session = Depends(get_db)
):
    weather_service = get_weather_service()
    
    # Get current weather
    current_data = await weather_service.get_current_weather(city)
    if not current_data:
        raise HTTPException(status_code=404, detail="City not found")
    
    # Get forecast
    forecast_data = await weather_service.get_forecast(city, days)
    
    # Process current weather
    current = CurrentWeather(
        city=current_data["name"],
        country=current_data["sys"]["country"],
        temperature=current_data["main"]["temp"],
        feels_like=current_data["main"]["feels_like"],
        temp_min=current_data["main"]["temp_min"],
        temp_max=current_data["main"]["temp_max"],
        humidity=current_data["main"]["humidity"],
        pressure=current_data["main"]["pressure"],
        wind_speed=current_data["wind"]["speed"],
        wind_deg=current_data["wind"]["deg"],
        visibility=current_data["visibility"],
        description=current_data["weather"][0]["description"],
        icon=current_data["weather"][0]["icon"],
        sunrise=current_data["sys"]["sunrise"],
        sunset=current_data["sys"]["sunset"],
        clouds=current_data["clouds"]["all"],
        dt=current_data["dt"],
        timezone=current_data.get("timezone")
    )
    
    # Process forecast - get daily data
    forecast_list = []
    daily_data = {}
    
    if forecast_data and "list" in forecast_data:
        for item in forecast_data["list"]:
            dt = datetime.fromtimestamp(item["dt"])
            day_key = dt.strftime("%Y-%m-%d")
            
            if day_key not in daily_data:
                daily_data[day_key] = {
                    "dt": item["dt"],
                    "temp_min": item["main"]["temp_min"],
                    "temp_max": item["main"]["temp_max"],
                    "humidity": item["main"]["humidity"],
                    "description": item["weather"][0]["description"],
                    "icon": item["weather"][0]["icon"],
                    "pop": item["pop"],
                    "wind_speed": item["wind"]["speed"]
                }
            else:
                daily_data[day_key]["temp_min"] = min(daily_data[day_key]["temp_min"], item["main"]["temp_min"])
                daily_data[day_key]["temp_max"] = max(daily_data[day_key]["temp_max"], item["main"]["temp_max"])
    
    for day_key, day_data in list(daily_data.items())[:days]:
        forecast_list.append(ForecastDay(
            dt=day_data["dt"],
            day=get_day_name(day_data["dt"]),
            temp_min=round(day_data["temp_min"], 1),
            temp_max=round(day_data["temp_max"], 1),
            humidity=day_data["humidity"],
            description=day_data["description"],
            icon=day_data["icon"],
            pop=day_data["pop"],
            wind_speed=day_data["wind_speed"]
        ))
    
    # Process hourly data (next 24 hours)
    hourly_list = []
    if forecast_data and "list" in forecast_data:
        for item in forecast_data["list"][:8]:  # Next 24 hours (3-hour intervals)
            hourly_list.append(HourlyWeather(
                dt=item["dt"],
                time=get_time_from_timestamp(item["dt"]),
                temp=item["main"]["temp"],
                humidity=item["main"]["humidity"],
                description=item["weather"][0]["description"],
                icon=item["weather"][0]["icon"],
                pop=item["pop"],
                wind_speed=item["wind"]["speed"]
            ))
    
    # Get air quality
    air_quality = None
    if current_data.get("coord"):
        aqi_data = await weather_service.get_air_quality(
            current_data["coord"]["lat"], 
            current_data["coord"]["lon"]
        )
        if aqi_data and "list" in aqi_data:
            aqi = aqi_data["list"][0]
            air_quality = AirQuality(
                aqi=aqi["main"]["aqi"],
                pm2_5=aqi["components"]["pm2_5"],
                pm10=aqi["components"]["pm10"],
                co=aqi["components"]["co"],
                no2=aqi["components"]["no2"],
                o3=aqi["components"]["o3"],
                so2=aqi["components"]["so2"]
            )
    
    return WeatherResponse(
        current=current,
        forecast=forecast_list,
        hourly=hourly_list,
        air_quality=air_quality
    )

@router.get("/recommendations", response_model=WeatherRecommendation)
async def get_recommendations(
    city: str = Query(..., description="City name")
):
    weather_service = get_weather_service()
    data = await weather_service.get_current_weather(city)
    
    if not data:
        raise HTTPException(status_code=404, detail="City not found")
    
    temp = data["main"]["temp"]
    description = data["weather"][0]["description"].lower()
    humidity = data["main"]["humidity"]
    
    # Generate recommendations based on weather
    clothing = []
    food = []
    travel = []
    general = []
    
    # Temperature-based
    if temp < 10:
        clothing = ["Winter jacket", "Warm sweater", "Thermal innerwear", "Scarf", "Gloves"]
        food = ["Hot soup", "Warm tea", "Hot chocolate", "Coffee"]
        general = ["Stay warm", "Keep yourself covered", "Avoid prolonged outdoor exposure"]
    elif temp < 20:
        clothing = ["Light jacket", "Sweater", "Long sleeves"]
        food = ["Warm coffee", "Tea", "Light soup"]
        general = ["Layer your clothes", "Good weather for walking"]
    elif temp < 30:
        clothing = ["T-shirt", "Light pants", "Breathable fabrics"]
        food = ["Fresh juice", "Fruits", "Ice cream"]
        general = ["Stay hydrated", "Use sunscreen"]
    else:
        clothing = ["Light cotton clothes", "Shorts", "Sunhat"]
        food = ["Cold drinks", "Ice cream", "Fresh smoothies", "Watermelon"]
        general = ["Avoid sun exposure at noon", "Stay hydrated", "Use sunscreen SPF 30+"]
    
    # Weather condition-based
    if "rain" in description or "drizzle" in description:
        clothing.append("Raincoat")
        clothing.append("Waterproof shoes")
        travel = ["Avoid unnecessary travel", "Check road conditions", "Use public transport"]
        general.append("Carry umbrella ☔")
    elif "thunder" in description:
        travel = ["Stay indoors", "Avoid open areas", "Don't shelter under trees"]
        general.append("Storm warning - stay safe ⚡")
    elif "snow" in description:
        clothing.append("Snow boots")
        clothing.append("Insulated jacket")
        travel = ["Drive carefully", "Check road conditions"]
        general.append("Wear warm layers ❄️")
    elif "cloud" in description:
        clothing.append("Light layers")
        general.append("Good weather for outdoor activities")
    elif "clear" in description or "sunny" in description:
        clothing.append("Sunglasses")
        clothing.append("Sunhat")
        travel = ["Great day for outdoor activities", "Perfect for picnics"]
        general.append("Apply sunscreen")
        general.append("Stay hydrated")
    
    # Humidity-based
    if humidity > 80:
        general.append("High humidity - stay in AC when possible")
        clothing.append("Moisture-wicking clothes")
    
    return WeatherRecommendation(
        clothing=clothing,
        food=food,
        travel=travel,
        general=general
    )

@router.get("/air-quality")
async def get_air_quality(
    city: str = Query(..., description="City name"),
    current_user: User = Depends(get_current_user)
):
    weather_service = get_weather_service()
    data = await weather_service.get_current_weather(city)
    
    if not data or "coord" not in data:
        raise HTTPException(status_code=404, detail="City not found")
    
    aqi_data = await weather_service.get_air_quality(
        data["coord"]["lat"], 
        data["coord"]["lon"]
    )
    
    if not aqi_data or "list" not in aqi_data:
        raise HTTPException(status_code=404, detail="Air quality data not available")
    
    aqi = aqi_data["list"][0]
    return AirQuality(
        aqi=aqi["main"]["aqi"],
        pm2_5=aqi["components"]["pm2_5"],
        pm10=aqi["components"]["pm10"],
        co=aqi["components"]["co"],
        no2=aqi["components"]["no2"],
        o3=aqi["components"]["o3"],
        so2=aqi["components"]["so2"]
    )

@router.get("/alerts")
async def get_weather_alerts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    alerts = db.query(WeatherAlert).filter(
        WeatherAlert.user_id == current_user.id
    ).order_by(WeatherAlert.created_at.desc()).all()
    
    return alerts

@router.post("/alerts/check")
async def check_and_create_alerts(
    city: str = Query(..., description="City name"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    weather_service = get_weather_service()
    data = await weather_service.get_current_weather(city)
    
    if not data:
        raise HTTPException(status_code=404, detail="City not found")
    
    alerts_created = []
    
    # Check for various weather conditions
    temp = data["main"]["temp"]
    description = data["weather"][0]["description"].lower()
    
    # Storm warning
    if "thunder" in description:
        alert = WeatherAlert(
            user_id=current_user.id,
            alert_type="storm",
            message=f"Storm warning for {city}. Take necessary precautions!",
            city=city
        )
        db.add(alert)
        alerts_created.append("storm")
    
    # Heavy rain
    if "rain" in description and "heavy" in description:
        alert = WeatherAlert(
            user_id=current_user.id,
            alert_type="heavy_rain",
            message=f"Heavy rain expected in {city}. Avoid outdoor travel.",
            city=city
        )
        db.add(alert)
        alerts_created.append("heavy_rain")
    
    # Extreme heat
    if temp > 40:
        alert = WeatherAlert(
            user_id=current_user.id,
            alert_type="extreme_heat",
            message=f"Extreme heat warning for {city}. Stay hydrated and avoid sun exposure.",
            city=city
        )
        db.add(alert)
        alerts_created.append("extreme_heat")
    
    # Extreme cold
    if temp < -10:
        alert = WeatherAlert(
            user_id=current_user.id,
            alert_type="extreme_cold",
            message=f"Extreme cold warning for {city}. Stay warm and avoid prolonged exposure.",
            city=city
        )
        db.add(alert)
        alerts_created.append("extreme_cold")
    
    db.commit()
    
    return {"alerts_created": alerts_created, "count": len(alerts_created)}

