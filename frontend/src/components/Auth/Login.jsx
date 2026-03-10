import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { motion } from 'framer-motion';
import { Eye, EyeOff, AlertCircle, CheckCircle } from 'lucide-react';

const Login = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [showPassword, setShowPassword] = useState(false);
  const [formData, setFormData] = useState({
    email: '',
    username: '',
    password: '',
    rememberMe: false,
  });
  const [loading, setLoading] = useState(false);
  const [localError, setLocalError] = useState('');
  const { login, register, error } = useAuth();
  const navigate = useNavigate();

  // Email validation regex
  const isValidEmail = (email) => {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  };

  // Password validation
  const passwordChecks = {
    length: formData.password.length >= 6,
    hasContent: formData.password.length > 0,
  };
  
  const isPasswordValid = formData.password.length >= 6;

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
    setLocalError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLocalError('');
    
    // Validation
    if (!isLogin) {
      if (!formData.email) {
        setLocalError('Email is required');
        return;
      }
      // Validate email format
      if (!isValidEmail(formData.email)) {
        setLocalError('Please enter a valid email address');
        return;
      }
      if (!formData.username) {
        setLocalError('Username is required');
        return;
      }
      if (formData.username.length < 3) {
        setLocalError('Username must be at least 3 characters');
        return;
      }
      if (formData.password.length < 6) {
        setLocalError('Password must be at least 6 characters');
        return;
      }
    }
    
    setLoading(true);
    
    let success;
    let errorMessage = '';
    try {
      if (isLogin) {
        success = await login(formData.email || formData.username, formData.password);
        if (!success) {
          errorMessage = 'Invalid email/username or password';
        }
      } else {
        success = await register(formData.email, formData.username, formData.password);
        if (!success) {
          errorMessage = 'Registration failed. Please try again.';
        }
      }
      
      if (success) {
        navigate('/dashboard');
      } else if (errorMessage) {
        setLocalError(errorMessage);
      }
    } catch (err) {
      console.error('Auth error:', err);
      // Extract specific error message from backend
      const errorData = err.response?.data;
      let errorMsg = 'An error occurred. Please try again.';
      
      if (errorData?.detail) {
        if (Array.isArray(errorData.detail)) {
          // Pydantic validation error
          errorMsg = errorData.detail[0]?.msg || 'Validation error';
        } else if (typeof errorData.detail === 'string') {
          // Backend error message
          if (errorData.detail.includes('already registered')) {
            errorMsg = 'This email is already registered';
          } else if (errorData.detail.includes('already taken')) {
            errorMsg = 'This username is already taken';
          } else {
            errorMsg = errorData.detail;
          }
        }
      }
      setLocalError(errorMsg);
    }
    
    setLoading(false);
  };

  return (
    <div className="auth-page">
      <motion.div
        className="auth-card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="auth-header">
          <div className="auth-logo">🌤️</div>
          <h1 className="auth-title">WeatherWise AI</h1>
          <p className="auth-subtitle">
            {isLogin ? 'Welcome back! Please login to continue.' : 'Create an account to get started.'}
          </p>
        </div>

        <div className="auth-tabs">
          <button
            className={`auth-tab ${isLogin ? 'active' : ''}`}
            onClick={() => { setIsLogin(true); setLocalError(''); }}
            type="button"
          >
            Login
          </button>
          <button
            className={`auth-tab ${!isLogin ? 'active' : ''}`}
            onClick={() => { setIsLogin(false); setLocalError(''); }}
            type="button"
          >
            Sign Up
          </button>
        </div>

        {(error || localError) && (
          <div className="auth-error" style={{ 
            display: 'flex', 
            alignItems: 'center', 
            gap: '8px',
            padding: '12px 16px',
            marginBottom: '20px',
            background: 'rgba(239, 68, 68, 0.1)',
            border: '1px solid rgba(239, 68, 68, 0.3)',
            borderRadius: '8px',
            color: '#EF4444',
            fontSize: '14px'
          }}>
            <AlertCircle size={18} />
            <span>{error || localError}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="auth-form">
          {!isLogin && (
            <div className="form-group">
              <label>Email *</label>
              <input
                type="email"
                name="email"
                placeholder="Enter your email"
                value={formData.email}
                onChange={handleChange}
                required={!isLogin}
                style={{
                  borderColor: formData.email && !isValidEmail(formData.email) ? '#EF4444' : formData.email && isValidEmail(formData.email) ? '#10B981' : ''
                }}
              />
              {/* Email validation indicator */}
              {!isLogin && formData.email && (
                <div style={{ marginTop: '8px', fontSize: '12px' }}>
                  <div style={{ 
                    display: 'flex', 
                    alignItems: 'center',
                    gap: '6px',
                    color: isValidEmail(formData.email) ? '#10B981' : '#EF4444'
                  }}>
                    {isValidEmail(formData.email) ? <CheckCircle size={12} /> : <AlertCircle size={12} />}
                    <span>{isValidEmail(formData.email) ? 'Valid email format' : 'Invalid email format'}</span>
                  </div>
                </div>
              )}
            </div>
          )}

          <div className="form-group">
            <label>{isLogin ? 'Email or Username' : 'Username *'}</label>
            <input
              type="text"
              name="username"
              placeholder={isLogin ? 'Enter email or username' : 'Choose a username'}
              value={formData.username}
              onChange={handleChange}
              required={!isLogin}
            />
          </div>

          <div className="form-group">
            <label>Password *</label>
            <div style={{ position: 'relative' }}>
              <input
                type={showPassword ? 'text' : 'password'}
                name="password"
                placeholder="Enter your password"
                value={formData.password}
                onChange={handleChange}
                required
                style={{ paddingRight: '44px' }}
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                style={{
                  position: 'absolute',
                  right: '12px',
                  top: '50%',
                  transform: 'translateY(-50%)',
                  background: 'none',
                  border: 'none',
                  cursor: 'pointer',
                  color: '#6B7280',
                  padding: '4px'
                }}
              >
                {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
              </button>
            </div>
            
            {/* Password requirements - only show during registration */}
            {!isLogin && formData.password && (
              <div style={{ marginTop: '8px', fontSize: '12px' }}>
                <div style={{ 
                  display: 'flex', 
                  gap: '12px',
                  color: isPasswordValid ? '#10B981' : '#6B7280'
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                    {passwordChecks.length ? <CheckCircle size={12} /> : <AlertCircle size={12} />}
                    <span>6+ characters</span>
                  </div>
                </div>
              </div>
            )}
          </div>

          {isLogin && (
            <div className="auth-options">
              <div className="remember-me">
                <input
                  type="checkbox"
                  id="rememberMe"
                  name="rememberMe"
                  checked={formData.rememberMe}
                  onChange={handleChange}
                />
                <label htmlFor="rememberMe">Remember me</label>
              </div>
              <a href="#" className="forgot-link">Forgot password?</a>
            </div>
          )}

          <button type="submit" className="auth-submit" disabled={loading}>
            {loading ? 'Please wait...' : isLogin ? 'Login' : 'Create Account'}
          </button>
        </form>

        <div className="auth-divider">
          <span>or</span>
        </div>

        <div className="auth-footer" style={{ marginTop: '0' }}>
          {isLogin ? (
            <p>
              Don't have an account?{' '}
              <a href="#" onClick={(e) => { e.preventDefault(); setIsLogin(false); setLocalError(''); }}>
                Sign up
              </a>
            </p>
          ) : (
            <p>
              Already have an account?{' '}
              <a href="#" onClick={(e) => { e.preventDefault(); setIsLogin(true); setLocalError(''); }}>
                Login
              </a>
            </p>
          )}
        </div>
      </motion.div>
    </div>
  );
};

export default Login;

