import httpx
import json
from datetime import datetime
from typing import Optional, Dict, Any
from app.config import settings

class WeatherService:
    def __init__(self):
        self.api_key = settings.OPENWEATHER_API_KEY
        self.base_url = settings.OPENWEATHER_BASE_URL
    
    def _is_valid_api_key(self) -> bool:
        """Check if API key is valid (not placeholder)"""
        placeholder_keys = [
            "YOUR_OPENWEATHER_API_KEY_HERE",
            "your_api_key_here",
            "",
            None
        ]
        return self.api_key not in placeholder_keys
    
    async def get_current_weather(self, city: str) -> Optional[Dict[str, Any]]:
        """Get current weather for a city"""
        if not self._is_valid_api_key():
            return self._get_mock_current_weather(city)
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.base_url}/weather",
                    params={
                        "q": city,
                        "appid": self.api_key,
                        "units": "metric"
                    }
                )
                if response.status_code == 200:
                    return response.json()
                return None
            except Exception:
                return None
    
    async def get_forecast(self, city: str, days: int = 10) -> Optional[Dict[str, Any]]:
        """Get weather forecast for a city"""
        if not self._is_valid_api_key():
            return self._get_mock_forecast(city, days)
        
        async with httpx.AsyncClient() as client:
            try:
                # Using 5 day/3 hour forecast API (free tier)
                response = await client.get(
                    f"{self.base_url}/forecast",
                    params={
                        "q": city,
                        "appid": self.api_key,
                        "units": "metric",
                        "cnt": min(days * 8, 40)  # 8 forecasts per day
                    }
                )
                if response.status_code == 200:
                    return response.json()
                return None
            except Exception:
                return None
    
    async def get_air_quality(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """Get air quality data"""
        if not self.api_key:
            return self._get_mock_air_quality()
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"https://api.openweathermap.org/data/2.5/air_pollution",
                    params={
                        "lat": lat,
                        "lon": lon,
                        "appid": self.api_key
                    }
                )
                if response.status_code == 200:
                    return response.json()
                return None
            except Exception:
                return None
    
    def _get_mock_current_weather(self, city: str) -> Dict[str, Any]:
        """Mock current weather for demo purposes - varies by city"""
        import random
        
        # Different mock data for different cities
        # Extract city name - handle "City, Country" format
        city_clean = city.split(',')[0].strip().lower()
        
        # City-specific mock data with timezone offsets (in seconds)
        # IST = UTC+5:30 = 19800, etc.
        city_data = {
            # ===== INDIA - Major Cities & States =====
            # Telangana
            "hyderabad": {"temp": 28, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "secunderabad": {"temp": 27, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "warangal": {"temp": 26, "humidity": 50, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "karimnagar": {"temp": 27, "humidity": 52, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            # Maharashtra
            "mumbai": {"temp": 32, "humidity": 75, "description": "light rain", "icon": "10d", "country": "IN", "timezone": 19800},
            "pune": {"temp": 26, "humidity": 60, "description": "few clouds", "icon": "02d", "country": "IN", "timezone": 19800},
            "nagpur": {"temp": 27, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "nashik": {"temp": 25, "humidity": 58, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "aurangabad": {"temp": 26, "humidity": 45, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "solapur": {"temp": 28, "humidity": 40, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "kolhapur": {"temp": 25, "humidity": 70, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            "thane": {"temp": 31, "humidity": 72, "description": "light rain", "icon": "10d", "country": "IN", "timezone": 19800},
            # Delhi NCR
            "delhi": {"temp": 25, "humidity": 45, "description": "smoke", "icon": "50d", "country": "IN", "timezone": 19800},
            "new delhi": {"temp": 25, "humidity": 45, "description": "smoke", "icon": "50d", "country": "IN", "timezone": 19800},
            "gurgaon": {"temp": 24, "humidity": 48, "description": "haze", "icon": "50d", "country": "IN", "timezone": 19800},
            "noida": {"temp": 24, "humidity": 46, "description": "smoke", "icon": "50d", "country": "IN", "timezone": 19800},
            "faridabad": {"temp": 25, "humidity": 44, "description": "smoke", "icon": "50d", "country": "IN", "timezone": 19800},
            # Karnataka
            "bangalore": {"temp": 24, "humidity": 70, "description": "overcast clouds", "icon": "04d", "country": "IN", "timezone": 19800},
            "bengaluru": {"temp": 24, "humidity": 70, "description": "overcast clouds", "icon": "04d", "country": "IN", "timezone": 19800},
            "mysore": {"temp": 23, "humidity": 68, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "mysuru": {"temp": 23, "humidity": 68, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "mangalore": {"temp": 28, "humidity": 80, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            "mangaluru": {"temp": 28, "humidity": 80, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            "hubli": {"temp": 26, "humidity": 60, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "dharwad": {"temp": 25, "humidity": 62, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "belgaum": {"temp": 25, "humidity": 65, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            # Tamil Nadu
            "chennai": {"temp": 30, "humidity": 80, "description": "scattered clouds", "icon": "03d", "country": "IN", "timezone": 19800},
            "coimbatore": {"temp": 28, "humidity": 70, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "madurai": {"temp": 30, "humidity": 65, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "tiruchirappalli": {"temp": 29, "humidity": 68, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "salem": {"temp": 28, "humidity": 72, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            "tiruppur": {"temp": 27, "humidity": 70, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "vellore": {"temp": 28, "humidity": 65, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "thanjavur": {"temp": 29, "humidity": 70, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            # West Bengal
            "kolkata": {"temp": 29, "humidity": 72, "description": "haze", "icon": "50d", "country": "IN", "timezone": 19800},
            "howrah": {"temp": 29, "humidity": 72, "description": "haze", "icon": "50d", "country": "IN", "timezone": 19800},
            "durgapur": {"temp": 27, "humidity": 65, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "asansol": {"temp": 28, "humidity": 60, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "siliguri": {"temp": 24, "humidity": 75, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            # Gujarat
            "ahmedabad": {"temp": 30, "humidity": 50, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "surat": {"temp": 31, "humidity": 75, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "vadodara": {"temp": 29, "humidity": 55, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "rajkot": {"temp": 30, "humidity": 50, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "gandhinagar": {"temp": 29, "humidity": 52, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "bhavnagar": {"temp": 30, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "jamnagar": {"temp": 30, "humidity": 58, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            # Rajasthan
            "jaipur": {"temp": 27, "humidity": 40, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "jodhpur": {"temp": 28, "humidity": 35, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "udaipur": {"temp": 25, "humidity": 45, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "kota": {"temp": 27, "humidity": 42, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "bikaner": {"temp": 28, "humidity": 38, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "ajmer": {"temp": 26, "humidity": 40, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            # Uttar Pradesh
            "lucknow": {"temp": 26, "humidity": 55, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "kanpur": {"temp": 26, "humidity": 52, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "varanasi": {"temp": 27, "humidity": 50, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "agra": {"temp": 26, "humidity": 48, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "meerut": {"temp": 25, "humidity": 50, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "prayagraj": {"temp": 27, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "allahabad": {"temp": 27, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "aligarh": {"temp": 25, "humidity": 48, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "bareilly": {"temp": 25, "humidity": 52, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "moradabad": {"temp": 25, "humidity": 50, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            # Madhya Pradesh
            "bhopal": {"temp": 25, "humidity": 50, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "indore": {"temp": 24, "humidity": 52, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "jabalpur": {"temp": 25, "humidity": 48, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "gwalior": {"temp": 26, "humidity": 45, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "ujjain": {"temp": 25, "humidity": 50, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            # Punjab
            "chandigarh": {"temp": 23, "humidity": 50, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "ludhiana": {"temp": 24, "humidity": 55, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "amritsar": {"temp": 23, "humidity": 52, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "jalandhar": {"temp": 24, "humidity": 50, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "patiala": {"temp": 23, "humidity": 52, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            # Haryana
            "faridabad": {"temp": 25, "humidity": 44, "description": "smoke", "icon": "50d", "country": "IN", "timezone": 19800},
            "rohtak": {"temp": 25, "humidity": 46, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "panipat": {"temp": 24, "humidity": 48, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "karnal": {"temp": 24, "humidity": 50, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "hisar": {"temp": 26, "humidity": 42, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            # Bihar
            "patna": {"temp": 26, "humidity": 55, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "gaya": {"temp": 27, "humidity": 52, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "muzaffarpur": {"temp": 26, "humidity": 58, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            "bhagalpur": {"temp": 27, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "darbhanga": {"temp": 25, "humidity": 60, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            # Odisha
            "bhubaneswar": {"temp": 28, "humidity": 70, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "cuttack": {"temp": 28, "humidity": 72, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            "rourkela": {"temp": 26, "humidity": 65, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "berhampur": {"temp": 29, "humidity": 75, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            # Jharkhand
            "jamshedpur": {"temp": 27, "humidity": 65, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "dhanbad": {"temp": 26, "humidity": 60, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            "ranchi": {"temp": 25, "humidity": 62, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "bokaro": {"temp": 26, "humidity": 58, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            # Kerala
            "kochi": {"temp": 31, "humidity": 85, "description": "light rain", "icon": "10d", "country": "IN", "timezone": 19800},
            "thiruvananthapuram": {"temp": 30, "humidity": 82, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "kozhikode": {"temp": 31, "humidity": 80, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            "thrissur": {"temp": 30, "humidity": 78, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "malappuram": {"temp": 30, "humidity": 79, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            # Andhra Pradesh
            "visakhapatnam": {"temp": 29, "humidity": 75, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "vijayawada": {"temp": 30, "humidity": 70, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "guntur": {"temp": 30, "humidity": 68, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "tirupati": {"temp": 28, "humidity": 65, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "nellore": {"temp": 29, "humidity": 70, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "kakinada": {"temp": 30, "humidity": 75, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            # Uttarakhand
            "dehradun": {"temp": 22, "humidity": 55, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "haridwar": {"temp": 24, "humidity": 50, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "rishikesh": {"temp": 23, "humidity": 52, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            "almora": {"temp": 20, "humidity": 60, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            # Chhattisgarh
            "raipur": {"temp": 27, "humidity": 55, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "bhilai": {"temp": 27, "humidity": 52, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "bilaspur": {"temp": 28, "humidity": 50, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "durg": {"temp": 27, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            # Assam
            "guwahati": {"temp": 26, "humidity": 75, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            "silchar": {"temp": 25, "humidity": 80, "description": "rain", "icon": "10d", "country": "IN", "timezone": 19800},
            "Dibrugarh": {"temp": 25, "humidity": 78, "description": "cloudy", "icon": "04d", "country": "IN", "timezone": 19800},
            "jorhat": {"temp": 25, "humidity": 76, "description": "partly cloudy", "icon": "02d", "country": "IN", "timezone": 19800},
            # Other major cities
            "shimla": {"temp": 15, "humidity": 50, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "manali": {"temp": 12, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "srinagar": {"temp": 14, "humidity": 60, "description": "snow", "icon": "13d", "country": "IN", "timezone": 19800},
            "leh": {"temp": 8, "humidity": 40, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "goa": {"temp": 32, "humidity": 80, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "panaji": {"temp": 31, "humidity": 78, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            "margao": {"temp": 32, "humidity": 75, "description": "clear sky", "icon": "01d", "country": "IN", "timezone": 19800},
            "vasco": {"temp": 31, "humidity": 78, "description": "sunny", "icon": "01d", "country": "IN", "timezone": 19800},
            
            # ===== UNITED STATES =====
            "new york": {"temp": 15, "humidity": 60, "description": "clear sky", "icon": "01d", "country": "US", "timezone": -14400},
            "los angeles": {"temp": 22, "humidity": 45, "description": "sunny", "icon": "01d", "country": "US", "timezone": -25200},
            "chicago": {"temp": 10, "humidity": 55, "description": "cloudy", "icon": "04d", "country": "US", "timezone": -21600},
            "miami": {"temp": 28, "humidity": 80, "description": "partly cloudy", "icon": "02d", "country": "US", "timezone": -14400},
            "san francisco": {"temp": 18, "humidity": 65, "description": "fog", "icon": "50d", "country": "US", "timezone": -25200},
            "houston": {"temp": 26, "humidity": 70, "description": "partly cloudy", "icon": "02d", "country": "US", "timezone": -21600},
            "seattle": {"temp": 12, "humidity": 75, "description": "rain", "icon": "10d", "country": "US", "timezone": -28800},
            "boston": {"temp": 14, "humidity": 60, "description": "clear sky", "icon": "01d", "country": "US", "timezone": -14400},
            "denver": {"temp": 18, "humidity": 35, "description": "clear sky", "icon": "01d", "country": "US", "timezone": -25200},
            "phoenix": {"temp": 32, "humidity": 20, "description": "sunny", "icon": "01d", "country": "US", "timezone": -25200},
            "atlanta": {"temp": 20, "humidity": 55, "description": "partly cloudy", "icon": "02d", "country": "US", "timezone": -14400},
            "dallas": {"temp": 24, "humidity": 50, "description": "sunny", "icon": "01d", "country": "US", "timezone": -21600},
            "san diego": {"temp": 21, "humidity": 50, "description": "sunny", "icon": "01d", "country": "US", "timezone": -25200},
            "austin": {"temp": 25, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "US", "timezone": -21600},
            "portland": {"temp": 14, "humidity": 70, "description": "rain", "icon": "10d", "country": "US", "timezone": -28800},
            "las vegas": {"temp": 28, "humidity": 15, "description": "sunny", "icon": "01d", "country": "US", "timezone": -25200},
            "detroit": {"temp": 12, "humidity": 60, "description": "cloudy", "icon": "04d", "country": "US", "timezone": -18000},
            "minneapolis": {"temp": 8, "humidity": 65, "description": "snow", "icon": "13d", "country": "US", "timezone": -21600},
            "Philadelphia": {"temp": 16, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "US", "timezone": -14400},
            "washington": {"temp": 17, "humidity": 52, "description": "sunny", "icon": "01d", "country": "US", "timezone": -14400},
            
            # ===== UNITED KINGDOM =====
            "london": {"temp": 12, "humidity": 75, "description": "rain", "icon": "10d", "country": "GB", "timezone": 0},
            "manchester": {"temp": 11, "humidity": 78, "description": "rain", "icon": "10d", "country": "GB", "timezone": 0},
            "birmingham": {"temp": 11, "humidity": 76, "description": "cloudy", "icon": "04d", "country": "GB", "timezone": 0},
            "edinburgh": {"temp": 10, "humidity": 80, "description": "rain", "icon": "10d", "country": "GB", "timezone": 0},
            "glasgow": {"temp": 10, "humidity": 82, "description": "rain", "icon": "10d", "country": "GB", "timezone": 0},
            "liverpool": {"temp": 12, "humidity": 74, "description": "cloudy", "icon": "04d", "country": "GB", "timezone": 0},
            "bristol": {"temp": 12, "humidity": 72, "description": "partly cloudy", "icon": "02d", "country": "GB", "timezone": 0},
            
            # ===== EUROPE =====
            "paris": {"temp": 16, "humidity": 60, "description": "clear sky", "icon": "01d", "country": "FR", "timezone": 3600},
            "berlin": {"temp": 14, "humidity": 55, "description": "cloudy", "icon": "04d", "country": "DE", "timezone": 3600},
            "rome": {"temp": 20, "humidity": 50, "description": "sunny", "icon": "01d", "country": "IT", "timezone": 3600},
            "madrid": {"temp": 22, "humidity": 35, "description": "clear sky", "icon": "01d", "country": "ES", "timezone": 3600},
            "amsterdam": {"temp": 11, "humidity": 80, "description": "rain", "icon": "10d", "country": "NL", "timezone": 3600},
            "moscow": {"temp": 3, "humidity": 75, "description": "snow", "icon": "13d", "country": "RU", "timezone": 10800},
            "vienna": {"temp": 13, "humidity": 60, "description": "cloudy", "icon": "04d", "country": "AT", "timezone": 3600},
            "stockholm": {"temp": 5, "humidity": 70, "description": "snow", "icon": "13d", "country": "SE", "timezone": 3600},
            "oslo": {"temp": 3, "humidity": 75, "description": "snow", "icon": "13d", "country": "NO", "timezone": 3600},
            "copenhagen": {"temp": 8, "humidity": 80, "description": "rain", "icon": "10d", "country": "DK", "timezone": 3600},
            "helsinki": {"temp": 2, "humidity": 78, "description": "snow", "icon": "13d", "country": "FI", "timezone": 7200},
            "dublin": {"temp": 11, "humidity": 82, "description": "rain", "icon": "10d", "country": "IE", "timezone": 0},
            "lisbon": {"temp": 18, "humidity": 55, "description": "sunny", "icon": "01d", "country": "PT", "timezone": 0},
            "athens": {"temp": 19, "humidity": 50, "description": "sunny", "icon": "01d", "country": "GR", "timezone": 7200},
            "prague": {"temp": 12, "humidity": 55, "description": "cloudy", "icon": "04d", "country": "CZ", "timezone": 3600},
            "warsaw": {"temp": 10, "humidity": 65, "description": "cloudy", "icon": "04d", "country": "PL", "timezone": 3600},
            "budapest": {"temp": 14, "humidity": 50, "description": "sunny", "icon": "01d", "country": "HU", "timezone": 3600},
            "zurich": {"temp": 12, "humidity": 60, "description": "partly cloudy", "icon": "02d", "country": "CH", "timezone": 3600},
            "munich": {"temp": 13, "humidity": 58, "description": "cloudy", "icon": "04d", "country": "DE", "timezone": 3600},
            "brussels": {"temp": 13, "humidity": 65, "description": "rain", "icon": "10d", "country": "BE", "timezone": 3600},
            
            # ===== ASIA =====
            "tokyo": {"temp": 18, "humidity": 65, "description": "clear sky", "icon": "01d", "country": "JP", "timezone": 32400},
            "singapore": {"temp": 31, "humidity": 85, "description": "thunderstorm", "icon": "11d", "country": "SG", "timezone": 28800},
            "hong kong": {"temp": 25, "humidity": 78, "description": "cloudy", "icon": "04d", "country": "HK", "timezone": 28800},
            "shanghai": {"temp": 20, "humidity": 70, "description": "rain", "icon": "10d", "country": "CN", "timezone": 28800},
            "beijing": {"temp": 17, "humidity": 40, "description": "sunny", "icon": "01d", "country": "CN", "timezone": 28800},
            "seoul": {"temp": 16, "humidity": 55, "description": "clear sky", "icon": "01d", "country": "KR", "timezone": 32400},
            "bangkok": {"temp": 32, "humidity": 90, "description": "heavy rain", "icon": "09d", "country": "TH", "timezone": 25200},
            "dubai": {"temp": 35, "humidity": 25, "description": "sunny", "icon": "01d", "country": "AE", "timezone": 14400},
            "istanbul": {"temp": 18, "humidity": 65, "description": "rain", "icon": "10d", "country": "TR", "timezone": 10800},
            "kuala lumpur": {"temp": 30, "humidity": 85, "description": "thunderstorm", "icon": "11d", "country": "MY", "timezone": 28800},
            "jakarta": {"temp": 31, "humidity": 80, "description": "cloudy", "icon": "04d", "country": "ID", "timezone": 25200},
            "manila": {"temp": 30, "humidity": 78, "description": "partly cloudy", "icon": "02d", "country": "PH", "timezone": 28800},
            "taipei": {"temp": 24, "humidity": 70, "description": "rain", "icon": "10d", "country": "TW", "timezone": 28800},
            "ho chi minh city": {"temp": 32, "humidity": 82, "description": "thunderstorm", "icon": "11d", "country": "VN", "timezone": 25200},
            "hanoi": {"temp": 28, "humidity": 80, "description": "rain", "icon": "10d", "country": "VN", "timezone": 25200},
            "kathmandu": {"temp": 22, "humidity": 60, "description": "sunny", "icon": "01d", "country": "NP", "timezone": 20700},
            "colombo": {"temp": 29, "humidity": 80, "description": "thunderstorm", "icon": "11d", "country": "LK", "timezone": 19800},
            "dhaka": {"temp": 28, "humidity": 75, "description": "cloudy", "icon": "04d", "country": "BD", "timezone": 21600},
            "karachi": {"temp": 30, "humidity": 55, "description": "sunny", "icon": "01d", "country": "PK", "timezone": 18000},
            "lahore": {"temp": 28, "humidity": 50, "description": "sunny", "icon": "01d", "country": "PK", "timezone": 18000},
            "islamabad": {"temp": 26, "humidity": 48, "description": "clear sky", "icon": "01d", "country": "PK", "timezone": 18000},
            "riyadh": {"temp": 33, "humidity": 20, "description": "sunny", "icon": "01d", "country": "SA", "timezone": 10800},
            "doha": {"temp": 34, "humidity": 25, "description": "sunny", "icon": "01d", "country": "QA", "timezone": 10800},
            "kuwait city": {"temp": 35, "humidity": 22, "description": "sunny", "icon": "01d", "country": "KW", "timezone": 10800},
            "muscat": {"temp": 33, "humidity": 30, "description": "sunny", "icon": "01d", "country": "OM", "timezone": 14400},
            "baghdad": {"temp": 32, "humidity": 25, "description": "clear sky", "icon": "01d", "country": "IQ", "timezone": 10800},
            "tehran": {"temp": 22, "humidity": 35, "description": "sunny", "icon": "01d", "country": "IR", "timezone": 12600},
            "tel aviv": {"temp": 24, "humidity": 60, "description": "sunny", "icon": "01d", "country": "IL", "timezone": 10800},
            "jerusalem": {"temp": 22, "humidity": 55, "description": "sunny", "icon": "01d", "country": "IL", "timezone": 10800},
            
            # ===== OCEANIA =====
            "sydney": {"temp": 22, "humidity": 60, "description": "sunny", "icon": "01d", "country": "AU", "timezone": 39600},
            "melbourne": {"temp": 17, "humidity": 55, "description": "cloudy", "icon": "04d", "country": "AU", "timezone": 39600},
            "auckland": {"temp": 18, "humidity": 70, "description": "rain", "icon": "10d", "country": "NZ", "timezone": 46800},
            "wellington": {"temp": 15, "humidity": 72, "description": "windy", "icon": "50d", "country": "NZ", "timezone": 46800},
            "brisbane": {"temp": 25, "humidity": 65, "description": "sunny", "icon": "01d", "country": "AU", "timezone": 36000},
            "perth": {"temp": 24, "humidity": 50, "description": "sunny", "icon": "01d", "country": "AU", "timezone": 28800},
            "adelaide": {"temp": 20, "humidity": 55, "description": "partly cloudy", "icon": "02d", "country": "AU", "timezone": 34200},
            "canberra": {"temp": 18, "humidity": 52, "description": "sunny", "icon": "01d", "country": "AU", "timezone": 36000},
            
            # ===== SOUTH AMERICA =====
            "sao paulo": {"temp": 24, "humidity": 70, "description": "cloudy", "icon": "04d", "country": "BR", "timezone": -10800},
            "rio de janeiro": {"temp": 26, "humidity": 75, "description": "sunny", "icon": "01d", "country": "BR", "timezone": -10800},
            "buenos aires": {"temp": 20, "humidity": 65, "description": "partly cloudy", "icon": "02d", "country": "AR", "timezone": -10800},
            "lima": {"temp": 22, "humidity": 80, "description": "cloudy", "icon": "04d", "country": "PE", "timezone": -18000},
            "santiago": {"temp": 18, "humidity": 50, "description": "sunny", "icon": "01d", "country": "CL", "timezone": -14400},
            "bogota": {"temp": 18, "humidity": 75, "description": "cloudy", "icon": "04d", "country": "CO", "timezone": -18000},
            "caracas": {"temp": 28, "humidity": 70, "description": "partly cloudy", "icon": "02d", "country": "VE", "timezone": -14400},
            "quito": {"temp": 18, "humidity": 65, "description": "partly cloudy", "icon": "02d", "country": "EC", "timezone": -18000},
            "medellin": {"temp": 22, "humidity": 72, "description": "cloudy", "icon": "04d", "country": "CO", "timezone": -18000},
            
            # ===== AFRICA =====
            "cairo": {"temp": 28, "humidity": 40, "description": "sunny", "icon": "01d", "country": "EG", "timezone": 7200},
            "johannesburg": {"temp": 20, "humidity": 55, "description": "sunny", "icon": "01d", "country": "ZA", "timezone": 7200},
            "cape town": {"temp": 18, "humidity": 65, "description": "partly cloudy", "icon": "02d", "country": "ZA", "timezone": 7200},
            "lagos": {"temp": 30, "humidity": 80, "description": "thunderstorm", "icon": "11d", "country": "NG", "timezone": 3600},
            "nairobi": {"temp": 22, "humidity": 65, "description": "partly cloudy", "icon": "02d", "country": "KE", "timezone": 10800},
            "casablanca": {"temp": 20, "humidity": 70, "description": "cloudy", "icon": "04d", "country": "MA", "timezone": 3600},
            "addis ababa": {"temp": 20, "humidity": 60, "description": "partly cloudy", "icon": "02d", "country": "ET", "timezone": 10800},
            "accra": {"temp": 29, "humidity": 78, "description": "thunderstorm", "icon": "11d", "country": "GH", "timezone": 0},
            "tunis": {"temp": 22, "humidity": 60, "description": "sunny", "icon": "01d", "country": "TN", "timezone": 3600},
            "algiers": {"temp": 20, "humidity": 55, "description": "sunny", "icon": "01d", "country": "DZ", "timezone": 3600},
            
            # ===== CANADA =====
            "toronto": {"temp": 12, "humidity": 65, "description": "cloudy", "icon": "04d", "country": "CA", "timezone": -18000},
            "vancouver": {"temp": 14, "humidity": 70, "description": "rain", "icon": "10d", "country": "CA", "timezone": -28800},
            "montreal": {"temp": 10, "humidity": 68, "description": "snow", "icon": "13d", "country": "CA", "timezone": -18000},
            "calgary": {"temp": 8, "humidity": 55, "description": "sunny", "icon": "01d", "country": "CA", "timezone": -25200},
            "ottawa": {"temp": 11, "humidity": 65, "description": "cloudy", "icon": "04d", "country": "CA", "timezone": -18000},
            "edmonton": {"temp": 7, "humidity": 60, "description": "snow", "icon": "13d", "country": "CA", "timezone": -25200},
            "quebec city": {"temp": 8, "humidity": 70, "description": "snow", "icon": "13d", "country": "CA", "timezone": -18000},
            
            # ===== MEXICO & CENTRAL AMERICA =====
            "mexico city": {"temp": 20, "humidity": 50, "description": "sunny", "icon": "01d", "country": "MX", "timezone": -21600},
            "guadalajara": {"temp": 25, "humidity": 45, "description": "sunny", "icon": "01d", "country": "MX", "timezone": -21600},
            "cancun": {"temp": 28, "humidity": 75, "description": "partly cloudy", "icon": "02d", "country": "MX", "timezone": -18000},
            "puerto vallarta": {"temp": 27, "humidity": 70, "description": "sunny", "icon": "01d", "country": "MX", "timezone": -21600},
            "guatemala city": {"temp": 22, "humidity": 65, "description": "partly cloudy", "icon": "02d", "country": "GT", "timezone": -21600},
            "san jose": {"temp": 25, "humidity": 75, "description": "rain", "icon": "10d", "country": "CR", "timezone": -21600},
            "panama city": {"temp": 28, "humidity": 80, "description": "thunderstorm", "icon": "11d", "country": "PA", "timezone": -18000},
        }
        
        # Find matching city data - exact match first, then partial match
        data = None
        timezone = 0  # Default UTC
        
        # Try exact match first
        if city_clean in city_data:
            data = city_data[city_clean]
            timezone = data.get("timezone", 0)
        else:
            # Try partial match - check if any city name is contained in the search
            for city_key, city_info in city_data.items():
                if city_key in city_clean or city_clean in city_key:
                    data = city_info
                    timezone = data.get("timezone", 0)
                    break
        
        # Default data if city not found - use hash-based generation for unique cities
        if not data:
            # Use city name hash to generate consistent but varied data per city
            city_hash = sum(ord(c) for c in city_clean)
            timezone = (city_hash % 24) * 3600 - 43200  # Random timezone between -12h and +12h
            data = {
                "temp": 15 + (city_hash % 20),  # 15-34 range
                "humidity": 30 + (city_hash % 60),  # 30-89 range
                "description": ["clear sky", "cloudy", "sunny", "partly cloudy", "light rain"][city_hash % 5],
                "icon": ["01d", "02d", "03d", "04d", "10d"][city_hash % 5],
                "country": "XX"
            }
        
        # Calculate local time based on timezone
        utc_now = datetime.utcnow()
        local_timestamp = int((utc_now.timestamp() + timezone))
        
        return {
            "name": city.title(),
            "sys": {"country": data["country"], "sunrise": local_timestamp - 21600, "sunset": local_timestamp + 21600},
            "main": {
                "temp": data["temp"],
                "feels_like": data["temp"] - 2,
                "temp_min": data["temp"] - 4,
                "temp_max": data["temp"] + 4,
                "humidity": data["humidity"],
                "pressure": 1013
            },
            "wind": {"speed": 3.5, "deg": 180},
            "visibility": 10000,
            "clouds": {"all": 25},
            "weather": [{"description": data["description"], "icon": data["icon"]}],
            "dt": local_timestamp,
            "timezone": timezone
        }
    
    def _get_mock_forecast(self, city: str, days: int) -> Dict[str, Any]:
        """Mock forecast for demo purposes - varies by city"""
        import random
        
        # Extract city name - handle "City, Country" format
        city_clean = city.split(',')[0].strip().lower()
        
        # Get base temp from current weather lookup - matches _get_mock_current_weather
        city_data = {
            # ===== INDIA - Major Cities & States =====
            # Telangana
            "hyderabad": 28, "secunderabad": 27, "warangal": 26, "karimnagar": 27,
            # Maharashtra
            "mumbai": 32, "pune": 26, "nagpur": 27, "nashik": 25, "aurangabad": 26, "solapur": 28, "kolhapur": 25, "thane": 31,
            # Delhi NCR
            "delhi": 25, "new delhi": 25, "gurgaon": 24, "noida": 24, "faridabad": 25,
            # Karnataka
            "bangalore": 24, "bengaluru": 24, "mysore": 23, "mysuru": 23, "mangalore": 28, "mangaluru": 28, "hubli": 26, "dharwad": 25, "belgaum": 25,
            # Tamil Nadu
            "chennai": 30, "coimbatore": 28, "madurai": 30, "tiruchirappalli": 29, "salem": 28, "tiruppur": 27, "vellore": 28, "thanjavur": 29,
            # West Bengal
            "kolkata": 29, "howrah": 29, "durgapur": 27, "asansol": 28, "siliguri": 24,
            # Gujarat
            "ahmedabad": 30, "surat": 31, "vadodara": 29, "rajkot": 30, "gandhinagar": 29, "bhavnagar": 30, "jamnagar": 30,
            # Rajasthan
            "jaipur": 27, "jodhpur": 28, "udaipur": 25, "kota": 27, "bikaner": 28, "ajmer": 26,
            # Uttar Pradesh
            "lucknow": 26, "kanpur": 26, "varanasi": 27, "agra": 26, "meerut": 25, "prayagraj": 27, "allahabad": 27, "aligarh": 25, "bareilly": 25, "moradabad": 25,
            # Madhya Pradesh
            "bhopal": 25, "indore": 24, "jabalpur": 25, "gwalior": 26, "ujjain": 25,
            # Punjab
            "chandigarh": 23, "ludhiana": 24, "amritsar": 23, "jalandhar": 24, "patiala": 23,
            # Haryana
            "rohtak": 25, "panipat": 24, "karnal": 24, "hisar": 26,
            # Bihar
            "patna": 26, "gaya": 27, "muzaffarpur": 26, "bhagalpur": 27, "darbhanga": 25,
            # Odisha
            "bhubaneswar": 28, "cuttack": 28, "rourkela": 26, "berhampur": 29,
            # Jharkhand
            "jamshedpur": 27, "dhanbad": 26, "ranchi": 25, "bokaro": 26,
            # Kerala
            "kochi": 31, "thiruvananthapuram": 30, "kozhikode": 31, "thrissur": 30, "malappuram": 30,
            # Andhra Pradesh
            "visakhapatnam": 29, "vijayawada": 30, "guntur": 30, "tirupati": 28, "nellore": 29, "kakinada": 30,
            # Uttarakhand
            "dehradun": 22, "haridwar": 24, "rishikesh": 23, "almora": 20,
            # Chhattisgarh
            "raipur": 27, "bhilai": 27, "bilaspur": 28, "durg": 27,
            # Assam
            "guwahati": 26, "silchar": 25, "dibrugarh": 25, "jorhat": 25,
            # Other major cities
            "shimla": 15, "manali": 12, "srinagar": 14, "leh": 8,
            "goa": 32, "panaji": 31, "margao": 32, "vasco": 31,
            
            # ===== UNITED STATES =====
            "new york": 15, "los angeles": 22, "chicago": 10, "miami": 28, "san francisco": 18,
            "houston": 26, "seattle": 12, "boston": 14, "denver": 18, "phoenix": 32,
            "atlanta": 20, "dallas": 24, "san diego": 21, "austin": 25, "portland": 14,
            "las vegas": 28, "detroit": 12, "minneapolis": 8, "philadelphia": 16, "washington": 17,
            
            # ===== UNITED KINGDOM =====
            "london": 12, "manchester": 11, "birmingham": 11, "edinburgh": 10, "glasgow": 10,
            "liverpool": 12, "bristol": 12,
            
            # ===== EUROPE =====
            "paris": 16, "berlin": 14, "rome": 20, "madrid": 22, "amsterdam": 11, "moscow": 3,
            "vienna": 13, "stockholm": 5, "oslo": 3, "copenhagen": 8, "helsinki": 2,
            "dublin": 11, "lisbon": 18, "athens": 19, "prague": 12, "warsaw": 10,
            "budapest": 14, "zurich": 12, "munich": 13, "brussels": 13,
            
            # ===== ASIA =====
            "tokyo": 18, "singapore": 31, "hong kong": 25, "shanghai": 20, "beijing": 17,
            "seoul": 16, "bangkok": 32, "dubai": 35, "istanbul": 18, "kuala lumpur": 30,
            "jakarta": 31, "manila": 30, "taipei": 24, "ho chi minh city": 32, "hanoi": 28,
            "kathmandu": 22, "colombo": 29, "dhaka": 28, "karachi": 30, "lahore": 28,
            "islamabad": 26, "riyadh": 33, "doha": 34, "kuwait city": 35, "muscat": 33,
            "baghdad": 32, "tehran": 22, "tel aviv": 24, "jerusalem": 22,
            
            # ===== OCEANIA =====
            "sydney": 22, "melbourne": 17, "auckland": 18, "wellington": 15, "brisbane": 25,
            "perth": 24, "adelaide": 20, "canberra": 18,
            
            # ===== SOUTH AMERICA =====
            "sao paulo": 24, "rio de janeiro": 26, "buenos aires": 20, "lima": 22, "santiago": 18,
            "bogota": 18, "caracas": 28, "quito": 18, "medellin": 22,
            
            # ===== AFRICA =====
            "cairo": 28, "johannesburg": 20, "cape town": 18, "lagos": 30, "nairobi": 22,
            "casablanca": 20, "addis ababa": 20, "accra": 29, "tunis": 22, "algiers": 20,
            
            # ===== CANADA =====
            "toronto": 12, "vancouver": 14, "montreal": 10, "calgary": 8, "ottawa": 11,
            "edmonton": 7, "quebec city": 8,
            
            # ===== MEXICO & CENTRAL AMERICA =====
            "mexico city": 20, "guadalajara": 25, "cancun": 28, "puerto vallarta": 27,
            "guatemala city": 22, "san jose": 25, "panama city": 28,
        }
        
        # Try to find base temp from city data, otherwise use hash-based generation
        if city_clean in city_data:
            base_temp = city_data[city_clean]
        else:
            # Use city name hash for consistent variation
            city_hash = sum(ord(c) for c in city_clean)
            base_temp = 15 + (city_hash % 20)  # 15-34 range
        
        # Use city hash as seed for consistent random variation per city
        city_seed = sum(ord(c) for c in city_clean)
        random.seed(city_seed)
        
        forecasts = []
        weather_options = [
            {"description": "clear sky", "icon": "01d"},
            {"description": "few clouds", "icon": "02d"},
            {"description": "scattered clouds", "icon": "03d"},
            {"description": "overcast", "icon": "04d"},
            {"description": "light rain", "icon": "10d"},
            {"description": "partly cloudy", "icon": "02d"},
            {"description": "sunny", "icon": "01d"},
        ]
        
        for i in range(days):
            # Vary temp slightly each day based on day index + city seed
            day_temp = base_temp + ((city_seed + i * 7) % 7) - 3  # -3 to +3 variation
            weather = weather_options[(city_seed + i * 3) % len(weather_options)]
            
            day_data = {
                "dt": int(datetime.now().timestamp()) + i * 86400,
                "main": {
                    "temp": day_temp,
                    "temp_min": day_temp - 4,
                    "temp_max": day_temp + 4,
                    "humidity": 40 + ((city_seed + i * 5) % 50)  # 40-89 range
                },
                "weather": [weather],
                "wind": {"speed": 1.5 + ((city_seed + i * 11) % 45) / 10},  # 1.5-6.0 range
                "pop": 0.05 + ((city_seed + i * 13) % 55) / 100  # 0.05-0.6 range
            }
            forecasts.append(day_data)
        
        # Reset random seed
        random.seed()
        
        return {"list": forecasts}
    
    def _get_mock_air_quality(self) -> Dict[str, Any]:
        """Mock air quality for demo purposes"""
        return {
            "list": [{
                "main": {"aqi": 2},
                "components": {
                    "pm2_5": 15.5,
                    "pm10": 25.0,
                    "co": 250.0,
                    "no2": 20.0,
                    "o3": 50.0,
                    "so2": 10.0
                }
            }]
        }

# Singleton instance
weather_service = WeatherService()

def get_weather_service() -> WeatherService:
    return weather_service

