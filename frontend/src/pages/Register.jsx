import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth, HOBBIES } from '../context/AuthContext';
import { useAccessibility } from '../context/AccessibilityContext';
import './Register.css';

const Register = () => {
  const [formData, setFormData] = useState({
    displayName: '',
    email: '',
    password: '',
    confirmPassword: '',
    role: '',
    age: '',
    hobbies: [],
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { register } = useAuth();
  const { fontSize } = useAccessibility();
  const navigate = useNavigate();

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleHobbyToggle = (hobbyId) => {
    setFormData(prev => ({
      ...prev,
      hobbies: prev.hobbies.includes(hobbyId)
        ? prev.hobbies.filter(h => h !== hobbyId)
        : [...prev.hobbies, hobbyId]
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    // Validation
    if (!formData.displayName || !formData.email || !formData.password || !formData.role) {
      setError('Please fill in all required fields');
      return;
    }

    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    if (formData.password.length < 6) {
      setError('Password must be at least 6 characters');
      return;
    }

    if (formData.role !== 'admin' && formData.hobbies.length === 0) {
      setError('Please select at least one hobby');
      return;
    }

    setLoading(true);
    const result = await register(formData);
    
    if (result.success) {
      navigate('/dashboard');
    } else {
      setError(result.error);
    }
    
    setLoading(false);
  };

  const roleOptions = [
    { value: 'elderly', label: '👵 Elder / Grandparent', description: 'Share stories and wisdom with children' },
    { value: 'child', label: '👧 Child / Young Person', description: 'Connect with caring grandparents' },
    { value: 'admin', label: '👨‍💼 Admin / Volunteer', description: 'Help manage and facilitate connections' },
  ];

  return (
    <div className="register-page" style={{ fontSize: `${fontSize}rem` }}>
      <div className="register-container">
        <div className="register-header">
          <h1>Join BridgeGenerations 💕</h1>
          <p>Create an account to start connecting across generations</p>
        </div>

        <form onSubmit={handleSubmit} className="register-form">
          {error && (
            <div className="error-message" role="alert">
              ⚠️ {error}
            </div>
          )}

          {/* Role Selection */}
          <div className="form-section">
            <h3>I am registering as a...</h3>
            <div className="role-options">
              {roleOptions.map(option => (
                <label 
                  key={option.value} 
                  className={`role-option ${formData.role === option.value ? 'selected' : ''}`}
                >
                  <input
                    type="radio"
                    name="role"
                    value={option.value}
                    checked={formData.role === option.value}
                    onChange={handleChange}
                  />
                  <span className="role-label">{option.label}</span>
                  <span className="role-desc">{option.description}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Basic Info */}
          <div className="form-section">
            <h3>Your Information</h3>
            
            <div className="form-group">
              <label htmlFor="displayName">Display Name *</label>
              <input
                type="text"
                id="displayName"
                name="displayName"
                value={formData.displayName}
                onChange={handleChange}
                placeholder="How should we call you?"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="email">Email Address *</label>
              <input
                type="email"
                id="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                placeholder="your@email.com"
                required
              />
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="password">Password *</label>
                <input
                  type="password"
                  id="password"
                  name="password"
                  value={formData.password}
                  onChange={handleChange}
                  placeholder="At least 6 characters"
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="confirmPassword">Confirm Password *</label>
                <input
                  type="password"
                  id="confirmPassword"
                  name="confirmPassword"
                  value={formData.confirmPassword}
                  onChange={handleChange}
                  placeholder="Confirm your password"
                  required
                />
              </div>
            </div>

            {formData.role && formData.role !== 'admin' && (
              <div className="form-group">
                <label htmlFor="age">Age (optional)</label>
                <input
                  type="number"
                  id="age"
                  name="age"
                  value={formData.age}
                  onChange={handleChange}
                  placeholder="Your age"
                  min={formData.role === 'child' ? 5 : 50}
                  max={formData.role === 'child' ? 18 : 120}
                />
              </div>
            )}
          </div>

          {/* Hobbies Selection - Only for non-admin */}
          {formData.role && formData.role !== 'admin' && (
            <div className="form-section">
              <h3>Your Interests & Hobbies 🎯</h3>
              <p className="section-hint">
                Select your hobbies so we can match you with someone who shares your interests!
              </p>
              
              <div className="hobbies-grid">
                {HOBBIES.map(hobby => (
                  <label 
                    key={hobby.id}
                    className={`hobby-option ${formData.hobbies.includes(hobby.id) ? 'selected' : ''}`}
                  >
                    <input
                      type="checkbox"
                      checked={formData.hobbies.includes(hobby.id)}
                      onChange={() => handleHobbyToggle(hobby.id)}
                    />
                    <span className="hobby-emoji">{hobby.emoji}</span>
                    <span className="hobby-label">{hobby.label.replace(hobby.emoji + ' ', '')}</span>
                  </label>
                ))}
              </div>
            </div>
          )}

          <button 
            type="submit" 
            className="register-button"
            disabled={loading}
          >
            {loading ? 'Creating Account...' : 'Create Account'}
          </button>

          <p className="login-link">
            Already have an account? <Link to="/login">Login here</Link>
          </p>
        </form>
      </div>
    </div>
  );
};

export default Register;
