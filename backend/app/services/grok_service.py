import httpx
import json
from typing import Optional, Dict, Any, List
from app.config import settings

class GrokService:
    def __init__(self):
        self.api_key = settings.GROK_API_KEY
        self.base_url = settings.GROK_BASE_URL
    
    def _is_valid_api_key(self) -> bool:
        """Check if API key is valid (not placeholder)"""
        placeholder_keys = [
            "YOUR_GROK_API_KEY_HERE",
            "your_grok_api_key_here",
            "",
            None
        ]
        return self.api_key not in placeholder_keys
    
    async def get_chat_response(
        self, 
        user_message: str, 
        weather_context: Optional[Dict[str, Any]] = None,
        recommendations: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Optional[str]:
        """Get a chat response from Grok AI"""
        
        if not self._is_valid_api_key():
            return None
        
        # Build the system prompt with weather context
        system_prompt = self._build_system_prompt(weather_context, recommendations)
        
        # Build messages array
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history if available
        if conversation_history:
            messages.extend(conversation_history[-5:])  # Last 5 messages for context
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "grok-2",
                        "messages": messages,
                        "max_tokens": 500,
                        "temperature": 0.7
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    print(f"Grok API error: {response.status_code} - {response.text}")
                    return None
                    
            except Exception as e:
                print(f"Error calling Grok API: {str(e)}")
                return None
    
    def _build_system_prompt(
        self, 
        weather_context: Optional[Dict[str, Any]] = None,
        recommendations: Optional[Dict[str, Any]] = None
    ) -> str:
        """Build a detailed system prompt with weather information"""
        
        prompt = """You are WeatherWise AI, a friendly and helpful weather assistant. Your role is to provide accurate, practical, and personalized weather-related advice to users.

Guidelines:
1. Always be friendly, concise, and helpful
2. Provide specific advice based on the current weather conditions
3. Use the weather data provided to give accurate recommendations
4. Keep responses conversational and easy to understand
5. If you don't have weather data, ask the user to search for a city first
6. Include relevant emojis to make responses more engaging
7. Give practical advice about clothing, activities, travel, and health based on weather

"""
        
        # Add weather context if available
        if weather_context:
            prompt += f"""
CURRENT WEATHER INFORMATION:
- Location: {weather_context.get('city', 'Unknown')}, {weather_context.get('country', '')}
- Temperature: {weather_context.get('temperature', 'N/A')}°C (feels like {weather_context.get('feels_like', 'N/A')}°C)
- Conditions: {weather_context.get('description', 'Unknown')}
- Humidity: {weather_context.get('humidity', 'N/A')}%
- Wind Speed: {weather_context.get('wind_speed', 'N/A')} m/s
- High: {weather_context.get('temp_max', 'N/A')}°C, Low: {weather_context.get('temp_min', 'N/A')}°C

"""
        
        # Add recommendations if available
        if recommendations:
            prompt += "USER'S PERSONALIZED RECOMMENDATIONS:\n"
            if recommendations.get('clothing'):
                prompt += f"- Clothing: {', '.join(recommendations['clothing'][:3])}\n"
            if recommendations.get('food'):
                prompt += f"- Food & Drinks: {', '.join(recommendations['food'][:3])}\n"
            if recommendations.get('travel'):
                prompt += f"- Travel: {', '.join(recommendations['travel'][:3])}\n"
            if recommendations.get('general'):
                prompt += f"- General Tips: {', '.join(recommendations['general'][:3])}\n"
        
        prompt += """
Now, please respond to the user's question helpfully based on the weather information above. If the user asks about something unrelated to weather, politely redirect them to weather-related topics.
"""
        
        return prompt
    
    async def get_weather_insights(
        self,
        weather_data: Dict[str, Any],
        forecast_data: Optional[List[Dict[str, Any]]] = None
    ) -> Optional[str]:
        """Get AI-generated weather insights and analysis"""
        
        if not self._is_valid_api_key():
            return None
        
        system_prompt = """You are a weather analyst providing insights and analysis. 
Provide brief, informative insights about the weather data presented.
Focus on trends, patterns, and practical implications.
Keep responses under 200 words."""
        
        user_message = f"""Analyze the current weather and forecast:

Current Weather:
{json.dumps(weather_data, indent=2)}

Forecast:
{json.dumps(forecast_data[:5] if forecast_data else [], indent=2)}

Provide weather insights and any notable patterns or advice."""
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "grok-2",
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_message}
                        ],
                        "max_tokens": 300,
                        "temperature": 0.5
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    return None
                    
            except Exception as e:
                print(f"Error getting weather insights: {str(e)}")
                return None


# Singleton instance
grok_service = GrokService()

def get_grok_service() -> GrokService:
    return grok_service

