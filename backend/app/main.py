from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from app.routers import auth, weather, user, favorites
from app.routers.grok import router as grok_router
from app.database import engine, Base
import json

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="WeatherWise AI API",
    description="AI-Powered Weather Web Application API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(weather.router)
app.include_router(user.router)
app.include_router(favorites.router)
app.include_router(grok_router)

@app.get("/")
async def root():
    data = {
        "message": "Welcome to WeatherWise AI API",
        "version": "1.0.0",
        "docs": "/docs"
    }
    return Response(
        content=json.dumps(data, indent=4),
        media_type="application/json",
        status_code=200
    )

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

