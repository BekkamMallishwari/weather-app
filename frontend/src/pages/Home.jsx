import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { 
  Cloud, Sun, CloudRain, CloudSnow, CloudLightning, Wind,
  Thermometer, MapPin, Sparkles, Bell, Star, Shield,
  Globe, Smartphone, Zap, Heart
} from 'lucide-react';

const Home = () => {
  const features = [
    {
      icon: <Globe size={24} />,
      title: "Global Coverage",
      description: "Weather data for over 200+ countries and 100,000+ cities worldwide"
    },
    {
      icon: <Sparkles size={24} />,
      title: "AI-Powered Insights",
      description: "Smart recommendations tailored to current weather conditions"
    },
    {
      icon: <Thermometer size={24} />,
      title: "10-Day Forecast",
      description: "Plan ahead with accurate hourly and daily predictions"
    },
    {
      icon: <Bell size={24} />,
      title: "Weather Alerts",
      description: "Stay informed with severe weather notifications"
    },
    {
      icon: <Shield size={24} />,
      title: "Air Quality",
      description: "Monitor AQI and pollutants for healthier decisions"
    },
    {
      icon: <Smartphone size={24} />,
      title: "Favorites",
      description: "Save your favorite locations for quick access"
    }
  ];

  const popularCities = [
    "Mumbai, India",
    "Delhi, India", 
    "Bangalore, India",
    "Hyderabad, India",
    "Chennai, India",
    "Kolkata, India",
    "London, UK",
    "New York, US",
    "Tokyo, Japan",
    "Paris, France"
  ];

  return (
    <div className="home-page">
      {/* Animated Background */}
      <div className="home-bg">
        <div className="bg-gradient-1"></div>
        <div className="bg-gradient-2"></div>
        <div className="bg-shapes">
          <motion.div 
            className="shape shape-1"
            animate={{ 
              y: [0, -20, 0],
              rotate: [0, 5, 0]
            }}
            transition={{ duration: 6, repeat: Infinity }}
          >
            <Sun size={40} />
          </motion.div>
          <motion.div 
            className="shape shape-2"
            animate={{ 
              y: [0, -15, 0],
              x: [0, 10, 0]
            }}
            transition={{ duration: 5, repeat: Infinity }}
          >
            <Cloud size={35} />
          </motion.div>
          <motion.div 
            className="shape shape-3"
            animate={{ 
              y: [0, -25, 0],
              rotate: [0, -10, 0]
            }}
            transition={{ duration: 7, repeat: Infinity }}
          >
            <CloudRain size={35} />
          </motion.div>
          <motion.div 
            className="shape shape-4"
            animate={{ 
              x: [0, 15, 0],
              y: [0, -10, 0]
            }}
            transition={{ duration: 4, repeat: Infinity }}
          >
            <Wind size={30} />
          </motion.div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="home-nav">
        <div className="home-nav-logo">
          <span className="logo-icon">🌤️</span>
          <span className="logo-text">WeatherWise</span>
        </div>
        <div className="home-nav-links">
          <Link to="/auth" className="nav-link">Login</Link>
          <Link to="/auth" className="nav-btn-primary">Get Started</Link>
        </div>
      </nav>

      {/* Hero Section */}
      <motion.div 
        className="hero-section"
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
      >
        <div className="hero-badge">
          <Zap size={14} />
          <span>AI-Powered Weather Intelligence</span>
        </div>
        
        <h1 className="hero-title">
          Your Personal
          <span className="gradient-text"> Weather Companion</span>
        </h1>
        
        <p className="hero-subtitle">
          Get accurate weather forecasts, air quality data, and smart recommendations 
          for any location worldwide. Powered by advanced AI technology.
        </p>

        {/* Quick Search */}
        <div className="hero-search">
          <Link to="/weather" className="hero-search-btn">
            <MapPin size={18} />
            <span>Search any city...</span>
          </Link>
        </div>

        {/* Popular Cities */}
        <div className="popular-cities">
          <span className="popular-label">Popular:</span>
          <div className="popular-tags">
            {popularCities.map((city, index) => (
              <Link 
                key={index}
                to={`/weather?city=${encodeURIComponent(city)}`}
                className="popular-tag"
              >
                {city}
              </Link>
            ))}
          </div>
        </div>
      </motion.div>

      {/* Features Grid */}
      <motion.div 
        className="features-section"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.3, duration: 0.8 }}
      >
        <h2 className="section-title">Everything You Need</h2>
        <p className="section-subtitle">
          Comprehensive weather data and smart insights at your fingertips
        </p>
        
        <div className="features-grid">
          {features.map((feature, index) => (
            <motion.div 
              key={index}
              className="feature-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 * index }}
              whileHover={{ y: -5 }}
            >
              <div className="feature-icon">{feature.icon}</div>
              <h3 className="feature-title">{feature.title}</h3>
              <p className="feature-description">{feature.description}</p>
            </motion.div>
          ))}
        </div>
      </motion.div>

      {/* Stats Section */}
      <motion.div 
        className="stats-section"
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.5, duration: 0.8 }}
      >
        <div className="stats-grid">
          <div className="stat-item">
            <div className="stat-number">200+</div>
            <div className="stat-label">Countries</div>
          </div>
          <div className="stat-item">
            <div className="stat-number">100K+</div>
            <div className="stat-label">Cities</div>
          </div>
          <div className="stat-item">
            <div className="stat-number">10</div>
            <div className="stat-label">Day Forecast</div>
          </div>
          <div className="stat-item">
            <div className="stat-number">24/7</div>
            <div className="stat-label">Updates</div>
          </div>
        </div>
      </motion.div>

      {/* CTA Section */}
      <motion.div 
        className="cta-section"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.7, duration: 0.8 }}
      >
        <div className="cta-card">
          <div className="cta-content">
            <h2 className="cta-title">Ready to Get Started?</h2>
            <p className="cta-subtitle">
              Create a free account to save favorite locations and get personalized weather alerts
            </p>
            <div className="cta-buttons">
              <Link to="/auth" className="cta-btn-primary">
                Sign Up Free
                <ArrowRight size={18} />
              </Link>
              <Link to="/weather" className="cta-btn-secondary">
                Try Without Account
              </Link>
            </div>
          </div>
        </div>
      </motion.div>

      {/* Footer */}
      <footer className="home-footer">
        <div className="footer-content">
          <div className="footer-brand">
            <span className="logo-icon">🌤️</span>
            <span>WeatherWise</span>
          </div>
          <p className="footer-text">
            Made with <Heart size={14} className="heart-icon" /> for weather lovers
          </p>
        </div>
      </footer>
    </div>
  );
};

// ArrowRight icon component
const ArrowRight = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <line x1="5" y1="12" x2="19" y2="12"></line>
    <polyline points="12 5 19 12 12 19"></polyline>
  </svg>
);

export default Home;

