import { useState, useEffect, useRef } from 'react';
import { useLocation, useNavigate, Link } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Search, MapPin, Star, Clock, Wind, Droplets, Eye, Gauge, 
  Sun, Moon as MoonIcon, Sunrise, Sunset, TrendingUp, Leaf, Utensils, 
  Plane, Shirt, AlertTriangle, X, ChevronRight, CloudRain,
  Calendar
} from 'lucide-react';
import { weatherAPI, favoritesAPI, userAPI } from '../../services/api';
import { useAuth } from '../../context/AuthContext';
import AIChatbot from '../Weather/AIChatbot';
import { getUniqueLocations } from '../../data/locations';

// Weather icons mapping
const getWeatherIcon = (icon) => {
  const iconMap = {
    '01d': '☀️', '01n': '🌙',
    '02d': '⛅', '02n': '☁️',
    '03d': '☁️', '03n': '☁️',
    '04d': '☁️', '04n': '☁️',
    '09d': '🌧️', '09n': '🌧️',
    '10d': '🌦️', '10n': '🌧️',
    '11d': '⛈️', '11n': '⛈️',
    '13d': '❄️', '13n': '❄️',
    '50d': '🌫️', '50n': '🌫️',
  };
  return iconMap[icon] || '🌤️';
};

// Check if it's Day or Night based on SEARCHED LOCATION'S local time
// Uses sunrise/sunset times from the weather API for accurate day/night detection
const isDayTime = (weather) => {
  if (!weather) {
    // Default to day if no weather data
    const hours = new Date().getHours();
    return hours >= 6 && hours < 18;
  }
  
  // If we have sunrise/sunset data, use it for accurate day/night detection
  if (weather.sunrise && weather.sunset) {
    const now = Math.floor(Date.now() / 1000); // Current time in Unix timestamp
    return now >= weather.sunrise && now < weather.sunset;
  }
  
  // Fallback: use timezone-based calculation
  if (weather.timezone) {
    const now = new Date();
    const utcTime = now.getTime() + now.getTimezoneOffset() * 60000;
    const locationTime = new Date(utcTime + weather.timezone * 1000);
    const hours = locationTime.getHours();
    return hours >= 6 && hours < 18;
  }
  
  // Final fallback: use local browser time
  const hours = new Date().getHours();
  return hours >= 6 && hours < 18;
};

// Generate stars for night mode
const generateStars = () => {
  const stars = [];
  const numStars = 80;
  
  for (let i = 0; i < numStars; i++) {
    stars.push({
      id: i,
      left: `${Math.random() * 100}%`,
      top: `${Math.random() * 60}%`,
      size: Math.random() * 3 + 1,
      duration: Math.random() * 3 + 2,
      delay: Math.random() * 5,
      baseOpacity: Math.random() * 0.5 + 0.2,
      peakOpacity: Math.random() * 0.5 + 0.7,
    });
  }
  return stars;
};

// Popular cities for autocomplete - uses data from locations.js
const popularCities = getUniqueLocations();

const Dashboard = () => {
  const { user } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [searchCity, setSearchCity] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [weather, setWeather] = useState(null);
  const [forecast, setForecast] = useState([]);
  const [hourlyForecast, setHourlyForecast] = useState([]);
  const [recommendations, setRecommendations] = useState(null);
  const [airQuality, setAirQuality] = useState(null);
  const [loading, setLoading] = useState(false);
  const [searchHistory, setSearchHistory] = useState([]);
  const [favorites, setFavorites] = useState([]);
  const [showFavorites, setShowFavorites] = useState(false);
  const [stars, setStars] = useState([]);
  const searchRef = useRef(null);

  // Determine if it's day or night based on SEARCHED LOCATION'S timezone
  const isDay = isDayTime(weather);
  
  // Background class based on searched location's timezone
  const getBackgroundClass = () => {
    return `app-container ${isDay ? 'day-mode' : 'night-mode'}`;
  };

  // Load stars on mount
  useEffect(() => {
    setStars(generateStars());
  }, []);

  // Load user data on mount
  useEffect(() => {
    loadUserData();
  }, []);

  // Check for city passed from home page
  useEffect(() => {
    const city = location.state?.city;
    if (city) {
      searchWeather(city);
      navigate(location.pathname, { replace: true });
    }
  }, [location.state]);

  // Load user data when user changes
  useEffect(() => {
    loadUserData();
  }, [user]);

  // Close suggestions when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (searchRef.current && !searchRef.current.contains(event.target)) {
        setShowSuggestions(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const loadUserData = async () => {
    if (!user) {
      setSearchHistory([]);
      setFavorites([]);
      return;
    }
    try {
      const [historyRes, favoritesRes] = await Promise.all([
        userAPI.getSearchHistory(5),
        favoritesAPI.getFavorites(),
      ]);
      setSearchHistory(historyRes.data || []);
      setFavorites(favoritesRes.data || []);
    } catch (err) {
      console.error('Error loading user data:', err);
      setSearchHistory([]);
      setFavorites([]);
    }
  };

  const searchWeather = async (city) => {
    if (!city.trim()) return;
    setLoading(true);
    setShowSuggestions(false);
    setSuggestions([]);
    try {
      const [weatherRes, forecastRes, recsRes] = await Promise.all([
        weatherAPI.getCurrentWeather(city),
        weatherAPI.getForecast(city, 10),
        weatherAPI.getRecommendations(city),
      ]);
      
      setWeather(forecastRes.data.current);
      setForecast(forecastRes.data.forecast || []);
      setHourlyForecast(forecastRes.data.hourly || []);
      setRecommendations(recsRes.data);
      
      if (forecastRes.data.air_quality) {
        const aq = forecastRes.data.air_quality;
        const aqiLabels = ['', 'Good', 'Fair', 'Moderate', 'Poor', 'Very Poor'];
        setAirQuality({
          aqi: aq.aqi,
          status: aqiLabels[aq.aqi] || 'Unknown',
          description: getAQIDescription(aq.aqi),
          pm25: aq.pm2_5,
          pm10: aq.pm10,
          co: aq.co,
          no2: aq.no2,
          o3: aq.o3,
          so2: aq.so2
        });
      } else {
        setAirQuality({
          aqi: 2,
          status: 'Good',
          description: 'Air quality is satisfactory',
          pm25: 12,
          pm10: 25,
          co: 0.3,
          no2: 15,
          o3: 45,
          so2: 5
        });
      }
      
      setSearchCity(city);
      loadUserData();
    } catch (err) {
      console.error('Error fetching weather:', err);
      alert('City not found. Please try again.');
    }
    setLoading(false);
  };

  const getAQIDescription = (aqi) => {
    const descriptions = {
      1: 'Air quality is satisfactory, and air pollution poses little or no risk.',
      2: 'Air quality is acceptable. However, there may be a risk for some people.',
      3: 'Members of sensitive groups may experience health effects.',
      4: 'Everyone may begin to experience health effects.',
      5: 'Health warnings of emergency conditions. Everyone is more likely to be affected.'
    };
    return descriptions[aqi] || 'Unknown';
  };

  const handleSearch = (e) => {
    e.preventDefault();
    if (searchCity.trim()) {
      searchWeather(searchCity);
    }
  };

  const handleInputChange = (e) => {
    const value = e.target.value;
    setSearchCity(value);

    if (value.length > 0) {
      const filtered = popularCities.filter(city =>
        city.name.toLowerCase().includes(value.toLowerCase())
      );
      setSuggestions(filtered.slice(0, 20));
      setShowSuggestions(true);
    } else {
      setSuggestions([]);
      setShowSuggestions(false);
    }
  };

  const handleSuggestionClick = (cityName) => {
    setSearchCity(cityName);
    setShowSuggestions(false);
    searchWeather(cityName);
  };

  const handleHistoryClick = (city) => {
    searchWeather(city);
  };

  const handleFavoriteClick = async (city) => {
    setLoading(true);
    try {
      const [weatherRes, forecastRes, recsRes] = await Promise.all([
        weatherAPI.getCurrentWeather(city),
        weatherAPI.getForecast(city, 10),
        weatherAPI.getRecommendations(city),
      ]);
      
      setWeather(forecastRes.data.current);
      setForecast(forecastRes.data.forecast || []);
      setHourlyForecast(forecastRes.data.hourly || []);
      setRecommendations(recsRes.data);
      
      if (forecastRes.data.air_quality) {
        const aq = forecastRes.data.air_quality;
        const aqiLabels = ['', 'Good', 'Fair', 'Moderate', 'Poor', 'Very Poor'];
        setAirQuality({
          aqi: aq.aqi,
          status: aqiLabels[aq.aqi] || 'Unknown',
          description: getAQIDescription(aq.aqi),
          pm25: aq.pm2_5,
          pm10: aq.pm10,
          co: aq.co,
          no2: aq.no2,
          o3: aq.o3,
          so2: aq.so2
        });
      }
      setSearchCity(city);
    } catch (err) {
      console.error('Error fetching favorite weather:', err);
    }
    setLoading(false);
  };

  const addToFavorites = async () => {
    if (!weather) return;
    try {
      await favoritesAPI.addFavorite(weather.city, weather.country);
      loadUserData();
      alert(`${weather.city} added to favorites!`);
    } catch (err) {
      alert(err.response?.data?.detail || 'Error adding to favorites');
    }
  };

  const removeFromFavorites = async (city) => {
    try {
      await favoritesAPI.removeFavorite(city);
      loadUserData();
    } catch (err) {
      console.error('Error removing favorite:', err);
    }
  };

  // Get text color based on day/night - SIMPLIFIED
  // Day = BLACK text, Night = WHITE text
  const getTextColor = () => {
    return isDay ? 'text-black' : 'text-white';
  };

  // Get icon color for SVG icons
  const getIconColor = () => {
    return isDay ? '#1a1a1a' : '#ffffff';
  };

  return (
    <div className={getBackgroundClass()}>
      {/* Celestial Bodies - Sun or Moon */}
      {isDay ? (
        <div className="sun"></div>
      ) : (
        <div className="moon"></div>
      )}

      {/* Stars - Only show at night */}
      {!isDay && (
        <div className="stars">
          {stars.map((star) => (
            <div
              key={star.id}
              className="star"
              style={{
                left: star.left,
                top: star.top,
                width: `${star.size}px`,
                height: `${star.size}px`,
                animationDuration: `${star.duration}s`,
                animationDelay: `${star.delay}s`,
                '--base-opacity': star.baseOpacity,
                '--peak-opacity': star.peakOpacity,
              }}
            />
          ))}
        </div>
      )}

      {/* Clouds - Only show during day */}
      {isDay && (
        <>
          <div className="cloud cloud-1"></div>
          <div className="cloud cloud-2"></div>
          <div className="cloud cloud-3"></div>
        </>
      )}

      {/* Navigation */}
      <nav className="nav-container">
        <div className="nav-logo">
          <span className="nav-logo-icon">🌤️</span>
          <span>WeatherWise</span>
        </div>
        <div className="nav-menu">
          <Link to="/" className={`btn btn-secondary btn-sm`}>
            🏠 Home
          </Link>
          <button 
            className={`btn btn-secondary btn-sm`}
            title={isDay ? "Currently Day Mode" : "Currently Night Mode"}
          >
            {isDay ? <Sun size={18} /> : <MoonIcon size={18} />}
            <span className="hide-mobile">{isDay ? 'Day' : 'Night'}</span>
          </button>
          <div className="nav-user">
            <div className="nav-avatar">
              {user?.username?.charAt(0).toUpperCase() || 'U'}
            </div>
            <span className="hide-mobile">{user?.username || 'Guest'}</span>
          </div>
          <button 
            className={`btn btn-secondary btn-sm`}
            onClick={() => setShowFavorites(!showFavorites)}
          >
            {showFavorites ? <CloudRain size={18} /> : <Star size={18} />}
            <span className="hide-mobile">{showFavorites ? 'Weather' : 'Favorites'}</span>
          </button>
        </div>
      </nav>

      <div className="main-content">
        <div className="dashboard-container">
          {/* Search Bar with Autocomplete */}
          <motion.div
            className="search-container"
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <form onSubmit={handleSearch} className="search-box" ref={searchRef}>
              <div className="search-input-wrapper">
                <Search className="search-icon" size={20} style={{ color: getIconColor() }} />
                <input
                  type="text"
                  className="search-input"
                  placeholder="Search for a city..."
                  value={searchCity}
                  onChange={handleInputChange}
                  onFocus={() => searchCity.length > 0 && setShowSuggestions(true)}
                />
              </div>
              <button type="submit" className="search-btn" disabled={loading}>
                <Search size={18} />
                <span className="hide-mobile">Search</span>
              </button>
            </form>
            
            {/* Autocomplete Suggestions */}
            <AnimatePresence>
              {showSuggestions && suggestions.length > 0 && (
                <motion.div
                  className="suggestions-dropdown"
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                >
                  {suggestions.map((city, index) => (
                    <div
                      key={index}
                      className="suggestion-item"
                      onClick={() => handleSuggestionClick(city.name)}
                    >
                      <MapPin size={16} />
                      <span>{city.name}</span>
                    </div>
                  ))}
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>

          <AnimatePresence mode="wait">
            {loading ? (
              <motion.div
                key="loading"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="loading-container"
              >
                <div className="spinner"></div>
              </motion.div>
            ) : weather ? (
              <motion.div
                key="weather"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.5 }}
              >
                <div className="dashboard-grid">
                  {/* Main Weather Content */}
                  <div className="weather-main-content">
                    {/* Current Weather Card */}
                    <div className={`glass-card current-weather ${getTextColor()}`}>
                      <div className="weather-main-info">
                        <div className={`weather-location ${getTextColor()}`}>
                          <MapPin size={24} style={{ color: getIconColor() }} />
                          {weather.city}, {weather.country}
                          <button 
                            onClick={addToFavorites}
                            className="favorite-btn"
                            title="Add to favorites"
                          >
                            <Star size={24} fill="none" style={{ color: getIconColor() }} />
                          </button>
                        </div>
                        <div className="weather-icon-large">
                          {getWeatherIcon(weather.icon)}
                        </div>
                        <div className={`weather-temp ${getTextColor()}`}>
                          {Math.round(weather.temperature)}<span>°C</span>
                        </div>
                        <div className={`weather-desc ${getTextColor()}`}>{weather.description}</div>
                        <div className={`weather-feels ${getTextColor()}`}>
                          Feels like {Math.round(weather.feels_like)}° • 
                          H: {Math.round(weather.temp_max)}° L: {Math.round(weather.temp_min)}°
                        </div>
                      </div>

                      {/* Weather Details Grid */}
                      <div className="weather-details">
                        <motion.div 
                          className={`detail-card`}
                          whileHover={{ scale: 1.05 }}
                        >
                          <div className="detail-icon">
                            <Droplets size={24} style={{ color: getIconColor() }} />
                          </div>
                          <div className="detail-value">{weather.humidity}%</div>
                          <div className="detail-label">Humidity</div>
                        </motion.div>
                        
                        <motion.div 
                          className={`detail-card`}
                          whileHover={{ scale: 1.05 }}
                        >
                          <div className="detail-icon">
                            <Wind size={24} style={{ color: getIconColor() }} />
                          </div>
                          <div className="detail-value">{weather.wind_speed} m/s</div>
                          <div className="detail-label">Wind Speed</div>
                        </motion.div>
                        
                        <motion.div 
                          className={`detail-card`}
                          whileHover={{ scale: 1.05 }}
                        >
                          <div className="detail-icon">
                            <Eye size={24} style={{ color: getIconColor() }} />
                          </div>
                          <div className="detail-value">{Math.round(weather.visibility / 1000)} km</div>
                          <div className="detail-label">Visibility</div>
                        </motion.div>
                        
                        <motion.div 
                          className={`detail-card`}
                          whileHover={{ scale: 1.05 }}
                        >
                          <div className="detail-icon">
                            <Gauge size={24} style={{ color: getIconColor() }} />
                          </div>
                          <div className="detail-value">{weather.pressure} hPa</div>
                          <div className="detail-label">Pressure</div>
                        </motion.div>
                      </div>
                    </div>

                    {/* Hourly Forecast */}
                    {hourlyForecast.length > 0 && (
                      <div className={`glass-card hourly-forecast`}>
                        <h3 className={`section-title`}>
                          <Clock size={20} style={{ color: getIconColor() }} />
                          Hourly Forecast
                        </h3>
                        <div className="hourly-scroll">
                          {hourlyForecast.slice(0, 24).map((hour, index) => (
                            <div 
                              key={index} 
                              className={`hourly-item ${index === 0 ? 'active' : ''}`}
                            >
                              <div className="hourly-time">
                                {index === 0 ? 'Now' : hour.time}
                              </div>
                              <div className="hourly-icon">
                                {getWeatherIcon(hour.icon)}
                              </div>
                              <div className="hourly-temp">
                                {Math.round(hour.temp)}°
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* 10-Day Forecast */}
                    {forecast.length > 0 && (
                      <div className={`glass-card daily-forecast`}>
                        <h3 className={`section-title`}>
                          <Calendar size={20} style={{ color: getIconColor() }} />
                          10-Day Forecast
                        </h3>
                        <div className="daily-list">
                          {forecast.map((day, index) => (
                            <motion.div 
                              key={index}
                              className="daily-item"
                              initial={{ opacity: 0, x: -20 }}
                              animate={{ opacity: 1, x: 0 }}
                              transition={{ delay: index * 0.05 }}
                            >
                              <div className="daily-day">{day.day}</div>
                              <div className="daily-icon">
                                {getWeatherIcon(day.icon)}
                              </div>
                              <div className="temp-high">{Math.round(day.temp_max)}°</div>
                              <div className="temp-low">{Math.round(day.temp_min)}°</div>
                              <div className="daily-precip">
                                <Droplets size={14} />
                                {Math.round((day.pop || 0) * 100)}%
                              </div>
                            </motion.div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Air Quality */}
                    {airQuality && (
                      <div className={`glass-card air-quality`}>
                        <h3 className={`section-title`}>
                          <Leaf size={20} style={{ color: getIconColor() }} />
                          Air Quality
                        </h3>
                        <div className="aqi-indicator">
                          <div className="aqi-value">{airQuality.aqi}</div>
                          <div className="aqi-label">
                            <div className="aqi-status">{airQuality.status}</div>
                            <div className="aqi-desc">{airQuality.description}</div>
                          </div>
                        </div>
                        <div className="aqi-scale">
                          {['Good', 'Fair', 'Moderate', 'Poor', 'Very Poor'].map((level, i) => (
                            <div 
                              key={i}
                              className={`aqi-scale-item ${airQuality.aqi === i + 1 ? 'active' : ''}`}
                              style={{ 
                                background: i < 2 ? '#10B981' : i < 3 ? '#FBBF24' : i < 4 ? '#F97316' : '#EF4444'
                              }}
                            ></div>
                          ))}
                        </div>
                        <div className="pollutants-grid">
                          <div className="pollutant-item">
                            <div className="pollutant-name">PM2.5</div>
                            <div className="pollutant-value">{airQuality.pm25} µg/m³</div>
                          </div>
                          <div className="pollutant-item">
                            <div className="pollutant-name">PM10</div>
                            <div className="pollutant-value">{airQuality.pm10} µg/m³</div>
                          </div>
                          <div className="pollutant-item">
                            <div className="pollutant-name">O₃</div>
                            <div className="pollutant-value">{airQuality.o3} µg/m³</div>
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Smart Recommendations */}
                    {recommendations && (
                      <div className={`glass-card recommendations`}>
                        <h3 className={`section-title`}>
                          <TrendingUp size={20} style={{ color: getIconColor() }} />
                          Smart Recommendations
                        </h3>
                        <div className="recommendations-grid">
                          <div className="recommendation-card">
                            <div className="recommendation-header">
                              <Shirt size={20} style={{ color: getIconColor() }} />
                              <span className="recommendation-title">Clothing</span>
                            </div>
                            <ul className="recommendation-list">
                              {recommendations.clothing?.map((item, i) => (
                                <li key={i}>{item}</li>
                              ))}
                            </ul>
                          </div>
                          <div className="recommendation-card">
                            <div className="recommendation-header">
                              <Utensils size={20} style={{ color: getIconColor() }} />
                              <span className="recommendation-title">Food & Dining</span>
                            </div>
                            <ul className="recommendation-list">
                              {recommendations.food?.map((item, i) => (
                                <li key={i}>{item}</li>
                              ))}
                            </ul>
                          </div>
                          <div className="recommendation-card">
                            <div className="recommendation-header">
                              <Plane size={20} style={{ color: getIconColor() }} />
                              <span className="recommendation-title">Travel</span>
                            </div>
                            <ul className="recommendation-list">
                              {recommendations.travel?.map((item, i) => (
                                <li key={i}>{item}</li>
                              ))}
                            </ul>
                          </div>
                          <div className="recommendation-card">
                            <div className="recommendation-header">
                              <AlertTriangle size={20} style={{ color: getIconColor() }} />
                              <span className="recommendation-title">General Tips</span>
                            </div>
                            <ul className="recommendation-list">
                              {recommendations.general?.map((item, i) => (
                                <li key={i}>{item}</li>
                              ))}
                            </ul>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Sidebar */}
                  <div className="sidebar">
                    {/* Search History */}
                    {searchHistory.length > 0 && (
                      <motion.div
                        className={`sidebar-section`}
                        initial={{ opacity: 0, x: 20 }}
                        animate={{ opacity: 1, x: 0 }}
                      >
                        <h3 className={`sidebar-title`}>
                          <Clock size={18} style={{ color: getIconColor() }} />
                          Recent Searches
                        </h3>
                        {searchHistory.map((item, index) => (
                          <div
                            key={index}
                            className="history-item"
                            onClick={() => handleHistoryClick(item.city)}
                          >
                            <div className="history-info">
                              <span className="history-icon">📍</span>
                              <div>
                                <div className="history-city">{item.city}</div>
                                <div className="history-country">{item.country}</div>
                              </div>
                            </div>
                            <ChevronRight size={18} color={getIconColor()} />
                          </div>
                        ))}
                      </motion.div>
                    )}

                    {/* Favorites */}
                    {favorites.length > 0 && (
                      <motion.div
                        className={`sidebar-section`}
                        initial={{ opacity: 0, x: 20 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: 0.1 }}
                      >
                        <h3 className={`sidebar-title`}>
                          <Star size={18} style={{ color: getIconColor() }} />
                          Favorite Cities
                        </h3>
                        {favorites.map((fav, index) => (
                          <div
                            key={index}
                            className="favorite-item"
                            onClick={() => handleFavoriteClick(fav.city)}
                          >
                            <div className="favorite-info">
                              <span className="favorite-icon">⭐</span>
                              <div>
                                <div className="favorite-city">{fav.city}</div>
                                <div className="favorite-country">{fav.country}</div>
                              </div>
                            </div>
                            <button
                              className="delete-btn"
                              onClick={(e) => {
                                e.stopPropagation();
                                removeFromFavorites(fav.city);
                              }}
                            >
                              <X size={16} />
                            </button>
                          </div>
                        ))}
                      </motion.div>
                    )}
                  </div>
                </div>
              </motion.div>
            ) : (
              <motion.div
                key="welcome"
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                className="glass-card welcome-state"
              >
                <div className="welcome-icon">🔍</div>
                <h2 className="welcome-title">Search for a City</h2>
                <p className="welcome-desc">
                  Enter a city name to get weather forecasts, 
                  air quality data, and smart recommendations.
                </p>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>

      {/* AI Chatbot */}
      <AIChatbot weather={weather} recommendations={recommendations} />
    </div>
  );
};

export default Dashboard;

