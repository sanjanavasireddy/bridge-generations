import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useAccessibility } from '../../context/AccessibilityContext';
import './Header.css';

const Header = () => {
  const { user, isAuthenticated, isAdmin, logout } = useAuth();
  const { fontSize, setFontSize, highContrast, toggleHighContrast } = useAccessibility();
  const [showAccessibility, setShowAccessibility] = useState(false);
  const [showUserMenu, setShowUserMenu] = useState(false);
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    setShowUserMenu(false);
    navigate('/');
  };

  return (
    <header className="header">
      <div className="header-container">
        <Link to="/" className="logo">
          <span className="logo-icon">🌉</span>
          <span className="logo-text">BridgeGenerations</span>
        </Link>

        <nav className="main-nav">
          <Link to="/">Home</Link>
          <Link to="/about">About</Link>
          <Link to="/campaigns">Campaigns</Link>
          <Link to="/donate">Donate</Link>
          
          {isAuthenticated && (
            <>
              <Link to="/dashboard" className="nav-dashboard">Dashboard</Link>
              <Link to="/inbox">Inbox</Link>
              {isAdmin && (
                <Link to="/admin/moderation" className="nav-admin">Admin</Link>
              )}
            </>
          )}
        </nav>

        <div className="header-actions">
          {isAuthenticated ? (
            <div className="user-menu-container">
              <button 
                className="user-menu-trigger"
                onClick={() => setShowUserMenu(!showUserMenu)}
                aria-expanded={showUserMenu}
              >
                <span className="user-avatar">{user.avatarEmoji}</span>
                <span className="user-name">{user.displayName}</span>
                <span className="dropdown-arrow">▼</span>
              </button>
              
              {showUserMenu && (
                <div className="user-dropdown">
                  <div className="user-dropdown-header">
                    <span className="dropdown-emoji">{user.avatarEmoji}</span>
                    <div>
                      <strong>{user.displayName}</strong>
                      <span className="user-role">{user.role}</span>
                    </div>
                  </div>
                  <div className="dropdown-divider"></div>
                  <Link to="/dashboard" onClick={() => setShowUserMenu(false)}>
                    📊 Dashboard
                  </Link>
                  <Link to="/profile" onClick={() => setShowUserMenu(false)}>
                    👤 Profile
                  </Link>
                  <Link to="/inbox" onClick={() => setShowUserMenu(false)}>
                    📬 Messages
                  </Link>
                  <div className="dropdown-divider"></div>
                  <button onClick={handleLogout} className="logout-btn">
                    🚪 Logout
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div className="auth-buttons">
              <Link to="/login" className="login-btn">Login</Link>
              <Link to="/register" className="register-btn">Register</Link>
            </div>
          )}

          <button 
            className="accessibility-toggle"
            onClick={() => setShowAccessibility(!showAccessibility)}
            aria-label="Accessibility options"
          >
            ♿
          </button>
        </div>

        {showAccessibility && (
          <div className="accessibility-panel">
            <h4>Accessibility Options</h4>
            <div className="accessibility-option">
              <label>Font Size</label>
              <div className="font-size-controls">
                <button 
                  onClick={() => setFontSize(Math.max(0.8, fontSize - 0.1))}
                  aria-label="Decrease font size"
                >
                  A-
                </button>
                <span>{Math.round(fontSize * 100)}%</span>
                <button 
                  onClick={() => setFontSize(Math.min(1.5, fontSize + 0.1))}
                  aria-label="Increase font size"
                >
                  A+
                </button>
              </div>
            </div>
            <div className="accessibility-option">
              <label>High Contrast</label>
              <button 
                onClick={toggleHighContrast}
                className={`contrast-toggle ${highContrast ? 'active' : ''}`}
              >
                {highContrast ? 'On' : 'Off'}
              </button>
            </div>
          </div>
        )}
      </div>
    </header>
  );
};

export default Header;
