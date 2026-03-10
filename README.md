# 🌤️ WeatherWise AI - Modern Weather Web Application

A modern, AI-powered weather web application with animated UI, smart recommendations, and time-based themes.

## ✨ Features

- **🔐 Authentication System**: Secure login/signup with JWT tokens
- **🌡️ Current Weather**: Real-time temperature, humidity, wind speed, pressure
- **📅 10-Day Forecast**: Extended weather predictions
- **💡 Smart Recommendations**: Weather-based clothing, food, and travel suggestions
- **🔍 Search History**: Quick access to previously searched cities
- **⭐ Favorite Cities**: Save and quickly view favorite locations
- **📍 Location Detection**: GPS-based current location weather
- **🌅 Animated Backgrounds**: Time-based UI (Morning, Afternoon, Evening, Night)
- **🎨 Glassmorphism Design**: Modern, clean UI with glass-effect cards

## 🛠️ Tech Stack

- **Frontend**: React.js + Vite
- **Backend**: FastAPI (Python)
- **Database**: SQLite (development) / MySQL (production)
- **Weather API**: OpenWeather API
- **Authentication**: JWT

## 📁 Project Structure

```
weather-app/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app entry point
│   │   ├── config.py         # Configuration
│   │   ├── database.py      # Database connection
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── auth/            # Authentication
│   │   ├── routers/         # API endpoints
│   │   └── services/        # Business logic
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── context/         # React context
│   │   ├── services/        # API services
│   │   └── styles/          # CSS styles
│   └── package.json
├── PROJECT_PLAN.md          # Project documentation
└── README.md                # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- OpenWeather API Key (free at https://openweathermap.org/api)

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd weather-app/backend
   ```

2. Create and activate virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   ```bash
   # Edit .env file and add your OpenWeather API key
   OPENWEATHER_API_KEY=your_api_key_here
   ```

5. Run the backend server:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd weather-app/frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

4. Open your browser and visit:
   ```
   http://localhost:5173
   ```

## 🔧 Configuration

### OpenWeather API Key

1. Sign up at https://openweathermap.org/
2. Get your free API key
3. Update `backend/.env` file:
   ```
   OPENWEATHER_API_KEY=your_actual_api_key
   ```

### Database

The app uses SQLite by default for easy setup. For production with MySQL:

1. Update `backend/.env`:
   ```
   DATABASE_URL=mysql+pymysql://username:password@localhost/weatherwise
   ```

## 📱 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user

### Weather
- `GET /api/weather/current?city={city}` - Get current weather
- `GET /api/weather/forecast?city={city}&days={days}` - Get forecast
- `GET /api/weather/recommendations?city={city}` - Get smart recommendations

### User
- `GET /api/user/profile` - Get user profile
- `GET /api/user/search-history` - Get search history

### Favorites
- `GET /api/favorites` - Get favorite cities
- `POST /api/favorites` - Add favorite city
- `DELETE /api/favorites/{city}` - Remove favorite city

## 🎨 UI Features

### Time-Based Themes
- **Morning (5 AM - 12 PM)**: Soft light blue sky with rising sun
- **Afternoon (12 PM - 6 PM)**: Bright blue sky with glowing sun
- **Evening (6 PM - 8 PM)**: Sunset gradient (orange, pink, purple)
- **Night (8 PM - 4 AM)**: Dark navy sky with moon and twinkling stars

### Weather Animations
- Sun glow animation during day
- Moon glow at night
- Stars twinkle (CSS keyframes)
- Clouds move slowly across sky
- Rain/Snow weather effects

## 📄 License

MIT License - Feel free to use this project for learning or commercial purposes.

---

Built with ❤️ using React.js and FastAPI

