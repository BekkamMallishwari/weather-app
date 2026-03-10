from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import User, FavoriteCity
from app.schemas import FavoriteCityCreate, FavoriteCityResponse
from app.auth.auth import get_current_user

router = APIRouter(prefix="/api/favorites", tags=["Favorites"])

@router.get("", response_model=List[FavoriteCityResponse])
async def get_favorites(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all favorite cities for the current user"""
    favorites = db.query(FavoriteCity).filter(
        FavoriteCity.user_id == current_user.id
    ).order_by(FavoriteCity.added_at.desc()).all()
    
    return favorites

@router.post("", response_model=FavoriteCityResponse)
async def add_favorite(
    favorite_data: FavoriteCityCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a city to favorites"""
    # Check if already exists
    existing = db.query(FavoriteCity).filter(
        FavoriteCity.user_id == current_user.id,
        FavoriteCity.city == favorite_data.city
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="City already in favorites")
    
    # Limit to 10 favorites
    count = db.query(FavoriteCity).filter(
        FavoriteCity.user_id == current_user.id
    ).count()
    
    if count >= 10:
        raise HTTPException(status_code=400, detail="Maximum 10 favorites allowed")
    
    favorite = FavoriteCity(
        user_id=current_user.id,
        city=favorite_data.city,
        country=favorite_data.country
    )
    db.add(favorite)
    db.commit()
    db.refresh(favorite)
    
    return favorite

@router.delete("/{city}")
async def remove_favorite(
    city: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove a city from favorites"""
    favorite = db.query(FavoriteCity).filter(
        FavoriteCity.user_id == current_user.id,
        FavoriteCity.city == city
    ).first()
    
    if not favorite:
        raise HTTPException(status_code=404, detail="City not in favorites")
    
    db.delete(favorite)
    db.commit()
    
    return {"message": f"{city} removed from favorites"}

@router.get("/weather/{city}")
async def get_favorite_weather(
    city: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get weather for a favorite city"""
    from app.services.weather_service import get_weather_service
    from app.schemas import CurrentWeather
    from app.models import SearchHistory
    
    # Verify it's a favorite
    favorite = db.query(FavoriteCity).filter(
        FavoriteCity.user_id == current_user.id,
        FavoriteCity.city == city
    ).first()
    
    if not favorite:
        raise HTTPException(status_code=404, detail="City not in favorites")
    
    # Get weather
    weather_service = get_weather_service()
    data = await weather_service.get_current_weather(city)
    
    if not data:
        raise HTTPException(status_code=404, detail="Weather data not available")
    
    # Save to history
    search = SearchHistory(
        user_id=current_user.id,
        city=city,
        country=data.get("sys", {}).get("country", "")
    )
    db.add(search)
    db.commit()
    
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
        dt=data["dt"]
    )

