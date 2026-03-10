from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from app.services.grok_service import get_grok_service

router = APIRouter(prefix="/api/ai", tags=["AI Chat"])


class ChatRequest(BaseModel):
    message: str
    weather_context: Optional[Dict[str, Any]] = None
    recommendations: Optional[Dict[str, Any]] = None
    conversation_history: Optional[List[Dict[str, str]]] = None


class ChatResponse(BaseModel):
    response: str
    success: bool
    error: Optional[str] = None


@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(request: ChatRequest):
    """
    Chat with Grok AI about weather
    """
    grok_service = get_grok_service()
    
    try:
        response = await grok_service.get_chat_response(
            user_message=request.message,
            weather_context=request.weather_context,
            recommendations=request.recommendations,
            conversation_history=request.conversation_history
        )
        
        if response:
            return ChatResponse(
                response=response,
                success=True
            )
        else:
            # Fallback to local response if API fails
            return ChatResponse(
                response="I'm having trouble connecting to the AI service right now. Please try again later!",
                success=False,
                error="AI service unavailable"
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class InsightsRequest(BaseModel):
    weather_data: Dict[str, Any]
    forecast_data: Optional[List[Dict[str, Any]]] = None


class InsightsResponse(BaseModel):
    insights: str
    success: bool


@router.post("/insights", response_model=InsightsResponse)
async def get_weather_insights(request: InsightsRequest):
    """
    Get AI-generated weather insights
    """
    grok_service = get_grok_service()
    
    try:
        insights = await grok_service.get_weather_insights(
            weather_data=request.weather_data,
            forecast_data=request.forecast_data
        )
        
        if insights:
            return InsightsResponse(
                insights=insights,
                success=True
            )
        else:
            return InsightsResponse(
                insights="Unable to generate insights at this time.",
                success=False
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def get_ai_status():
    """
    Check if AI service is available
    """
    grok_service = get_grok_service()
    is_available = grok_service._is_valid_api_key()
    
    return {
        "available": is_available,
        "service": "Grok AI (xAI)",
        "model": "grok-2" if is_available else None
    }

