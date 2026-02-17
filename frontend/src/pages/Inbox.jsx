import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Inbox.css';

const Inbox = () => {
  const { user, getMyLetters, markLetterRead, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState('received');
  
  const { received, sent } = getMyLetters();

  // Sort letters by date (newest first)
  const sortedReceived = [...received].sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
  const sortedSent = [...sent].sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));

  const unreadCount = received.filter(l => !l.read).length;

  // Redirect if not authenticated
  if (!isAuthenticated) {
    navigate('/login');
    return null;
  }

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffDays = Math.floor((now - date) / (1000 * 60 * 60 * 24));
    
    if (diffDays === 0) {
      return date.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', hour12: true });
    } else if (diffDays === 1) {
      return 'Yesterday';
    } else if (diffDays < 7) {
      return date.toLocaleDateString('en-US', { weekday: 'short' });
    } else {
      return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    }
  };

  const getPreview = (content, type) => {
    if (type === 'drawing') {
      return '🎨 Drawing';
    }
    return content.length > 80 ? content.substring(0, 80) + '...' : content;
  };

  const handleLetterClick = (letter) => {
    if (!letter.read && letter.recipientId === user.id) {
      markLetterRead(letter.id);
    }
    navigate(`/letter/${letter.id}`);
  };

  const letters = activeTab === 'received' ? sortedReceived : sortedSent;

  return (
    <div className="inbox-page">
      <div className="inbox-container">
        <div className="inbox-header">
          <h1>📬 My Letters</h1>
          <Link to="/compose" className="btn-compose">
            ✉️ Write Letter
          </Link>
        </div>

        {/* Tabs */}
        <div className="inbox-tabs">
          <button
            className={`tab ${activeTab === 'received' ? 'active' : ''}`}
            onClick={() => setActiveTab('received')}
          >
            📥 Received
            {unreadCount > 0 && <span className="badge">{unreadCount}</span>}
          </button>
          <button
            className={`tab ${activeTab === 'sent' ? 'active' : ''}`}
            onClick={() => setActiveTab('sent')}
          >
            📤 Sent
          </button>
        </div>

        {/* Letters List */}
        <div className="letters-list">
          {letters.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">
                {activeTab === 'received' ? '📭' : '✉️'}
              </div>
              <h3>
                {activeTab === 'received' 
                  ? 'No letters yet' 
                  : 'You haven\'t sent any letters yet'}
              </h3>
              <p>
                {activeTab === 'received'
                  ? 'When someone sends you a letter, it will appear here.'
                  : 'Start by writing a letter to your connected friend!'}
              </p>
              {activeTab === 'sent' && (
                <Link to="/compose" className="btn-write">
                  ✉️ Write Your First Letter
                </Link>
              )}
            </div>
          ) : (
            letters.map(letter => (
              <div
                key={letter.id}
                className={`letter-item ${!letter.read && activeTab === 'received' ? 'unread' : ''}`}
                onClick={() => handleLetterClick(letter)}
              >
                <div className="letter-avatar">
                  {activeTab === 'received' ? letter.senderEmoji : '📤'}
                </div>
                <div className="letter-content">
                  <div className="letter-header">
                    <span className="letter-name">
                      {activeTab === 'received' ? letter.senderName : `To: ${letter.recipientName}`}
                    </span>
                    <span className="letter-date">{formatDate(letter.createdAt)}</span>
                  </div>
                  <div className="letter-preview">
                    {getPreview(letter.content, letter.type)}
                  </div>
                </div>
                {!letter.read && activeTab === 'received' && (
                  <div className="unread-dot"></div>
                )}
              </div>
            ))
          )}
        </div>

        {/* Stats */}
        {(received.length > 0 || sent.length > 0) && (
          <div className="inbox-stats">
            <div className="stat">
              <span className="stat-number">{received.length}</span>
              <span className="stat-label">Received</span>
            </div>
            <div className="stat">
              <span className="stat-number">{sent.length}</span>
              <span className="stat-label">Sent</span>
            </div>
            <div className="stat">
              <span className="stat-number">{unreadCount}</span>
              <span className="stat-label">Unread</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Inbox;
