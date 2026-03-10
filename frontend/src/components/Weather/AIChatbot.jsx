import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { MessageCircle, X, Send, Bot, User, Sparkles, Wifi, WifiOff } from 'lucide-react';
import { aiAPI } from '../../services/api';

const AIChatbot = ({ weather, recommendations }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'bot',
      content: "Hello! I'm WeatherWise AI powered by Grok. Ask me anything about the weather or get personalized recommendations! 🌤️"
    }
  ]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [aiStatus, setAiStatus] = useState('checking');
  const [useLocalFallback, setUseLocalFallback] = useState(false);
  const messagesEndRef = useRef(null);

  // Check AI status on mount
  useEffect(() => {
    checkAIStatus();
  }, []);

  // Scroll to bottom when messages change
  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const checkAIStatus = async () => {
    try {
      const response = await aiAPI.getStatus();
      if (response.data.available) {
        setAiStatus('connected');
        setUseLocalFallback(false);
      } else {
        setAiStatus('unavailable');
        setUseLocalFallback(true);
      }
    } catch (error) {
      console.error('Error checking AI status:', error);
      setAiStatus('error');
      setUseLocalFallback(true);
    }
  };

  const quickQuestions = [
    'What should I wear today?',
    'Is it a good day for outdoor activities?',
    'Should I bring an umbrella?',
    'What\'s the air quality like?'
  ];

  const handleSend = async (text = input) => {
    if (!text.trim()) return;
    
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: text
    };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsTyping(true);

    try {
      let response;
      
      // Prepare weather context
      const weatherContext = weather ? {
        city: weather.city,
        country: weather.country,
        temperature: weather.temperature,
        feels_like: weather.feels_like,
        temp_max: weather.temp_max,
        temp_min: weather.temp_min,
        description: weather.description,
        humidity: weather.humidity,
        wind_speed: weather.wind_speed,
        icon: weather.icon
      } : null;

      // Prepare conversation history (last 4 messages)
      const conversationHistory = messages
        .slice(-4)
        .map(msg => ({
          role: msg.type === 'user' ? 'user' : 'assistant',
          content: msg.content
        }));

      // Try to get AI response
      if (!useLocalFallback) {
        const aiResponse = await aiAPI.chat(
          text,
          weatherContext,
          recommendations,
          conversationHistory
        );
        
        if (aiResponse.data.success) {
          response = aiResponse.data.response;
        } else {
          // AI returned failure, use local fallback
          response = generateLocalResponse(text);
        }
      } else {
        // Use local fallback
        response = generateLocalResponse(text);
      }
      
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        type: 'bot',
        content: response
      }]);
    } catch (error) {
      console.error('Error getting AI response:', error);
      // Fallback to local response on error
      const fallbackResponse = generateLocalResponse(text);
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        type: 'bot',
        content: fallbackResponse
      }]);
    }
    
    setIsTyping(false);
  };

  // Local fallback responses when AI is unavailable
  const generateLocalResponse = (question) => {
    const q = question.toLowerCase();
    
    if (q.includes('wear') || q.includes('clothes') || q.includes('dress')) {
      if (recommendations?.clothing?.length > 0) {
        return `Based on the current weather in ${weather?.city || 'your location'}:\n\n${recommendations.clothing.slice(0, 3).map(item => `• ${item}`).join('\n')}`;
      }
      return "I'd recommend checking the current temperature and dressing in layers. Don't forget to check the humidity levels!";
    }

    if (q.includes('umbrella') || q.includes('rain')) {
      if (weather?.description?.toLowerCase().includes('rain')) {
        return 'Yes, definitely! It looks like rain is expected. Better to carry an umbrella! 🌧️';
      }
      if (weather?.humidity > 70) {
        return "There might be a chance of rain due to high humidity. It might be wise to carry an umbrella just in case!";
      }
      return "No umbrella needed for now! The sky looks clear, but it's always good to check back closer to your departure time.";
    }

    if (q.includes('outdoor') || q.includes('activity') || q.includes('exercise')) {
      const temp = weather?.temperature || 0;
      if (temp < 5 || temp > 35) {
        return `Not ideal for outdoor activities. The temperature is ${temp}°C which is quite extreme. Maybe consider indoor exercises instead! 🏠`;
      }
      if (weather?.wind_speed > 10) {
        return `The wind is quite strong (${weather.wind_speed} m/s). Indoor activities might be more comfortable, but light outdoor activities should be fine if you're dressed appropriately.`;
      }
      return `Perfect weather for outdoor activities! The temperature is ${temp}°C and conditions are favorable. Enjoy your time outside! 🌟`;
    }

    if (q.includes('air quality') || q.includes('pollution') || q.includes('aqi')) {
      return `The air quality is an important factor! ${weather?.aqi <= 2 ? 'Great for outdoor activities!' : 'Consider limiting prolonged outdoor exposure.'}`;
    }

    if (q.includes('temperature') || q.includes('hot') || q.includes('cold') || q.includes('warm')) {
      const temp = weather?.temperature || 'unknown';
      const feelsLike = weather?.feels_like || 'unknown';
      return `Current temperature in ${weather?.city || 'your area'} is ${temp}°C, but it feels like ${feelsLike}°C. The high is ${weather?.temp_max || '?'}° and low is ${weather?.temp_min || '?'}° today.`;
    }

    if (q.includes('humidity')) {
      return `The humidity level is ${weather?.humidity || 'unknown'}%. ${weather?.humidity > 70 ? "It's quite humid today - you might feel warmer than the actual temperature." : 'Comfortable humidity levels for outdoor activities.'}`;
    }

    if (q.includes('thank')) {
      return "You're welcome! Feel free to ask if you have any more questions about the weather! 😊";
    }

    if (q.includes('hello') || q.includes('hi') || q.includes('hey')) {
      return `Hi there! The current weather in ${weather?.city || 'your area'} is ${weather?.temperature || '?'}°C with ${weather?.description || 'clear skies'}. How can I help you today? 🌤️`;
    }

    if (!weather) {
      return "I'd love to help you with weather information! Please search for a city first to get the current weather data. 🔍";
    }

    return `Great question! Based on the current weather in ${weather?.city || 'your area'} (${weather?.temperature || '?'}°C, ${weather?.description || 'clear'}), I'd recommend being prepared. Feel free to ask about specific things like clothing, outdoor activities, or travel tips!`;
  };

  const handleQuickQuestion = (question) => {
    handleSend(question);
  };

  // Get status indicator color
  const getStatusColor = () => {
    switch (aiStatus) {
      case 'connected': return '#10B981';
      case 'unavailable': return '#EF4444';
      case 'checking': return '#FBBF24';
      default: return '#6B7280';
    }
  };

  return (
    <>
      {/* Chat Toggle Button */}
      <motion.button
        className="chat-toggle-btn"
        onClick={() => setIsOpen(!isOpen)}
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.95 }}
        style={{
          position: 'fixed',
          bottom: '24px',
          right: '24px',
          width: '60px',
          height: '60px',
          borderRadius: '50%',
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          border: 'none',
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 8px 32px rgba(102, 126, 234, 0.4)',
          zIndex: 1000
        }}
      >
        {isOpen ? (
          <X size={28} color="white" />
        ) : (
          <MessageCircle size={28} color="white" />
        )}
      </motion.button>

      {/* Chat Window */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 20, scale: 0.9 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.9 }}
            transition={{ type: 'spring', damping: 25 }}
            className="chat-window"
            style={{
              position: 'fixed',
              bottom: '100px',
              right: '24px',
              width: '380px',
              height: '520px',
              maxWidth: 'calc(100vw - 48px)',
              background: 'rgba(255, 255, 255, 0.98)',
              backdropFilter: 'blur(20px)',
              borderRadius: '24px',
              boxShadow: '0 25px 50px rgba(0, 0, 0, 0.25)',
              display: 'flex',
              flexDirection: 'column',
              overflow: 'hidden',
              zIndex: 1000
            }}
          >
            {/* Chat Header */}
            <div style={{
              padding: '16px 20px',
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              display: 'flex',
              alignItems: 'center',
              gap: '12px'
            }}>
              <div style={{
                width: '40px',
                height: '40px',
                borderRadius: '50%',
                background: 'rgba(255,255,255,0.2)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <Bot size={24} color="white" />
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ color: 'white', fontWeight: '600', fontSize: '16px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  WeatherWise AI
                  <Sparkles size={14} color="#fbbf24" />
                </div>
                <div style={{ color: 'rgba(255,255,255,0.8)', fontSize: '12px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  {aiStatus === 'connected' ? (
                    <>
                      <Wifi size={12} />
                      Grok AI Connected
                    </>
                  ) : aiStatus === 'checking' ? (
                    <>
                      <Wifi size={12} />
                      Connecting...
                    </>
                  ) : (
                    <>
                      <WifiOff size={12} />
                      Using Local Mode
                    </>
                  )}
                </div>
              </div>
              {/* Status Dot */}
              <div style={{
                width: '10px',
                height: '10px',
                borderRadius: '50%',
                background: getStatusColor(),
                boxShadow: `0 0 8px ${getStatusColor()}`
              }} />
            </div>

            {/* Weather Context Banner */}
            {weather && (
              <div style={{
                padding: '12px 16px',
                background: aiStatus === 'connected' 
                  ? 'linear-gradient(90deg, rgba(16, 185, 129, 0.1) 0%, rgba(102, 126, 234, 0.1) 100%)'
                  : 'rgba(102, 126, 234, 0.1)',
                borderBottom: '1px solid rgba(0,0,0,0.05)',
                fontSize: '12px',
                color: '#666',
                display: 'flex',
                alignItems: 'center',
                gap: '8px'
              }}>
                <span style={{ fontSize: '16px' }}>
                  {getWeatherEmoji(weather.icon)}
                </span>
                <span>
                  {weather.city}: {weather.temperature}°C, {weather.description}
                </span>
              </div>
            )}

            {/* Messages */}
            <div style={{
              flex: 1,
              overflow: 'auto',
              padding: '16px',
              display: 'flex',
              flexDirection: 'column',
              gap: '12px',
              background: '#f9fafb'
            }}>
              {messages.map((msg) => (
                <motion.div
                  key={msg.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  style={{
                    display: 'flex',
                    gap: '10px',
                    alignItems: 'flex-start',
                    justifyContent: msg.type === 'user' ? 'flex-end' : 'flex-start'
                  }}
                >
                  {msg.type === 'bot' && (
                    <div style={{
                      width: '32px',
                      height: '32px',
                      borderRadius: '50%',
                      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      flexShrink: 0
                    }}>
                      <Bot size={18} color="white" />
                    </div>
                  )}
                  <div style={{
                    maxWidth: '75%',
                    padding: '12px 16px',
                    borderRadius: '18px',
                    fontSize: '14px',
                    lineHeight: '1.5',
                    whiteSpace: 'pre-wrap',
                    background: msg.type === 'user' 
                      ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
                      : 'white',
                    color: msg.type === 'user' ? 'white' : '#333',
                    borderBottomRightRadius: msg.type === 'user' ? '4px' : '18px',
                    borderBottomLeftRadius: msg.type === 'bot' ? '4px' : '18px',
                    boxShadow: msg.type === 'bot' ? '0 2px 8px rgba(0,0,0,0.08)' : 'none'
                  }}>
                    {msg.content}
                  </div>
                  {msg.type === 'user' && (
                    <div style={{
                      width: '32px',
                      height: '32px',
                      borderRadius: '50%',
                      background: 'rgba(0,0,0,0.1)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      flexShrink: 0
                    }}>
                      <User size={18} color="#666" />
                    </div>
                  )}
                </motion.div>
              ))}
              
              {isTyping && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  style={{
                    display: 'flex',
                    gap: '10px',
                    alignItems: 'flex-start'
                  }}
                >
                  <div style={{
                    width: '32px',
                    height: '32px',
                    borderRadius: '50%',
                    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}>
                    <Bot size={18} color="white" />
                  </div>
                  <div style={{
                    padding: '12px 16px',
                    borderRadius: '18px',
                    background: 'white',
                    boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
                  }}>
                    <div style={{ display: 'flex', gap: '4px' }}>
                      <span style={{
                        width: '8px',
                        height: '8px',
                        borderRadius: '50%',
                        background: '#999',
                        animation: 'bounce 1.4s infinite ease-in-out'
                      }} />
                      <span style={{
                        width: '8px',
                        height: '8px',
                        borderRadius: '50%',
                        background: '#999',
                        animation: 'bounce 1.4s infinite ease-in-out 0.2s'
                      }} />
                      <span style={{
                        width: '8px',
                        height: '8px',
                        borderRadius: '50%',
                        background: '#999',
                        animation: 'bounce 1.4s infinite ease-in-out 0.4s'
                      }} />
                    </div>
                  </div>
                </motion.div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Quick Questions */}
            {messages.length <= 2 && (
              <div style={{
                padding: '0 16px 12px',
                display: 'flex',
                flexWrap: 'wrap',
                gap: '8px'
              }}>
                {quickQuestions.map((q, i) => (
                  <button
                    key={i}
                    onClick={() => handleQuickQuestion(q)}
                    style={{
                      padding: '8px 12px',
                      fontSize: '12px',
                      border: '1px solid rgba(102, 126, 234, 0.3)',
                      borderRadius: '20px',
                      background: 'rgba(102, 126, 234, 0.1)',
                      color: '#667eea',
                      cursor: 'pointer',
                      transition: 'all 0.2s'
                    }}
                  >
                    {q}
                  </button>
                ))}
              </div>
            )}

            {/* Input */}
            <div style={{
              padding: '16px',
              borderTop: '1px solid rgba(0,0,0,0.1)',
              display: 'flex',
              gap: '10px',
              background: 'white'
            }}>
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSend()}
                placeholder={weather ? "Ask about the weather..." : "Search for a city first..."}
                disabled={!weather}
                style={{
                  flex: 1,
                  padding: '12px 16px',
                  borderRadius: '24px',
                  border: '1px solid rgba(0,0,0,0.1)',
                  outline: 'none',
                  fontSize: '14px',
                  background: weather ? 'white' : '#f3f4f6'
                }}
              />
              <button
                onClick={() => handleSend()}
                disabled={!input.trim() || !weather}
                style={{
                  width: '44px',
                  height: '44px',
                  borderRadius: '50%',
                  border: 'none',
                  background: input.trim() && weather
                    ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
                    : '#ccc',
                  cursor: input.trim() && weather ? 'pointer' : 'not-allowed',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center'
                }}
              >
                <Send size={18} color="white" />
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
      
      <style>{`
        @keyframes bounce {
          0%, 80%, 100% { transform: translateY(0); }
          40% { transform: translateY(-6px); }
        }
      `}</style>
    </>
  );
};

// Helper function to get weather emoji from icon code
const getWeatherEmoji = (icon) => {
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

export default AIChatbot;

