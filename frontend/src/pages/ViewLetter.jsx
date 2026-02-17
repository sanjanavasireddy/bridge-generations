import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './ViewLetter.css';

const ViewLetter = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user, getMyLetters, markLetterRead, isAuthenticated } = useAuth();
  const [letter, setLetter] = useState(null);

  const { received, sent } = getMyLetters();
  const allLetters = [...received, ...sent];

  useEffect(() => {
    const foundLetter = allLetters.find(l => l.id === id);
    if (foundLetter) {
      setLetter(foundLetter);
      // Mark as read if it's a received letter
      if (!foundLetter.read && foundLetter.recipientId === user?.id) {
        markLetterRead(id);
      }
    }
  }, [id, allLetters, user, markLetterRead]);

  // Redirect if not authenticated
  if (!isAuthenticated) {
    navigate('/login');
    return null;
  }

  if (!letter) {
    return (
      <div className="view-letter-page">
        <div className="letter-container not-found">
          <div className="not-found-icon">📭</div>
          <h2>Letter Not Found</h2>
          <p>This letter doesn't exist or you don't have permission to view it.</p>
          <Link to="/inbox" className="btn-back-inbox">← Back to Inbox</Link>
        </div>
      </div>
    );
  }

  const isReceived = letter.recipientId === user.id;
  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: 'numeric',
      minute: '2-digit'
    });
  };

  return (
    <div className="view-letter-page">
      <div className="letter-container">
        <div className="letter-nav">
          <button onClick={() => navigate('/inbox')} className="btn-back">
            ← Back to Inbox
          </button>
        </div>

        <div className="letter-paper">
          {/* Letter Header */}
          <div className="letter-header-info">
            <div className="letter-from-to">
              {isReceived ? (
                <>
                  <span className="label">From:</span>
                  <span className="sender-info">
                    <span className="avatar">{letter.senderEmoji}</span>
                    <span className="name">{letter.senderName}</span>
                  </span>
                </>
              ) : (
                <>
                  <span className="label">To:</span>
                  <span className="sender-info">
                    <span className="avatar">👤</span>
                    <span className="name">{letter.recipientName}</span>
                  </span>
                </>
              )}
            </div>
            <div className="letter-date">
              {formatDate(letter.createdAt)}
            </div>
          </div>

          {/* Letter Content */}
          <div className="letter-body">
            {letter.type === 'drawing' ? (
              <div className="drawing-content">
                <img 
                  src={letter.content} 
                  alt="Drawing from letter" 
                  className="letter-drawing"
                />
              </div>
            ) : (
              <div className="text-content">
                {letter.content.split('\n').map((paragraph, index) => (
                  <p key={index}>{paragraph}</p>
                ))}
              </div>
            )}
          </div>

          {/* Letter Footer */}
          <div className="letter-footer">
            {isReceived && letter.type === 'text' && (
              <div className="letter-signature">
                <span>With love,</span>
                <span className="signature-name">{letter.senderName} {letter.senderEmoji}</span>
              </div>
            )}
          </div>
        </div>

        {/* Actions */}
        <div className="letter-actions">
          {isReceived && (
            <Link 
              to={`/compose?to=${letter.senderId}`} 
              className="btn-reply"
            >
              ✉️ Reply to {letter.senderName}
            </Link>
          )}
          <Link to="/inbox" className="btn-inbox">
            📬 Back to Inbox
          </Link>
        </div>
      </div>
    </div>
  );
};

export default ViewLetter;
