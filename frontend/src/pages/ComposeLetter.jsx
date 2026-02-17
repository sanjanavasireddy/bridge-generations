import React, { useState, useRef, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './ComposeLetter.css';

const ComposeLetter = () => {
  const { user, getMyConnections, sendLetter, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  
  const [recipient, setRecipient] = useState(null);
  const [letterContent, setLetterContent] = useState('');
  const [letterType, setLetterType] = useState('text');
  const [isDrawing, setIsDrawing] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);
  
  const canvasRef = useRef(null);
  const contextRef = useRef(null);
  const [isCanvasDrawing, setIsCanvasDrawing] = useState(false);

  const connections = getMyConnections();

  // Pre-select recipient if passed via URL
  useEffect(() => {
    const recipientId = searchParams.get('to');
    if (recipientId && connections.length > 0) {
      const conn = connections.find(c => c.connectedUser?.id === recipientId);
      if (conn) {
        setRecipient(conn.connectedUser);
      }
    } else if (connections.length === 1) {
      setRecipient(connections[0].connectedUser);
    }
  }, [searchParams, connections]);

  // Initialize canvas
  useEffect(() => {
    if (letterType === 'drawing' && canvasRef.current) {
      const canvas = canvasRef.current;
      canvas.width = 500;
      canvas.height = 350;
      
      const context = canvas.getContext('2d');
      context.lineCap = 'round';
      context.strokeStyle = '#333';
      context.lineWidth = 3;
      context.fillStyle = 'white';
      context.fillRect(0, 0, canvas.width, canvas.height);
      contextRef.current = context;
    }
  }, [letterType]);

  // Redirect if not authenticated
  if (!isAuthenticated) {
    navigate('/login');
    return null;
  }

  // Check if user has connections
  if (connections.length === 0) {
    return (
      <div className="compose-page">
        <div className="compose-container no-connection">
          <div className="no-connection-icon">🔗</div>
          <h2>No Connections Yet</h2>
          <p>You haven't been connected with anyone yet. Once an admin connects you with a friend, you'll be able to write letters!</p>
          <button onClick={() => navigate('/dashboard')} className="btn-back">
            ← Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  const handleSelectRecipient = (connectedUser) => {
    setRecipient(connectedUser);
    setError('');
  };

  const startDrawing = ({ nativeEvent }) => {
    const { offsetX, offsetY } = nativeEvent;
    contextRef.current.beginPath();
    contextRef.current.moveTo(offsetX, offsetY);
    setIsCanvasDrawing(true);
  };

  const draw = ({ nativeEvent }) => {
    if (!isCanvasDrawing) return;
    const { offsetX, offsetY } = nativeEvent;
    contextRef.current.lineTo(offsetX, offsetY);
    contextRef.current.stroke();
  };

  const stopDrawing = () => {
    contextRef.current.closePath();
    setIsCanvasDrawing(false);
  };

  const clearCanvas = () => {
    const canvas = canvasRef.current;
    const context = canvas.getContext('2d');
    context.fillStyle = 'white';
    context.fillRect(0, 0, canvas.width, canvas.height);
  };

  const setColor = (color) => {
    if (contextRef.current) {
      contextRef.current.strokeStyle = color;
    }
  };

  const handleSend = async () => {
    if (!recipient) {
      setError('Please select a recipient');
      return;
    }

    let content = letterContent;
    
    if (letterType === 'drawing') {
      content = canvasRef.current.toDataURL('image/png');
      if (!content || content === 'data:,') {
        setError('Please draw something before sending');
        return;
      }
    } else if (!letterContent.trim()) {
      setError('Please write a message before sending');
      return;
    }

    setIsSending(true);
    setError('');

    try {
      const result = sendLetter(recipient.id, content, letterType);
      
      if (result.success) {
        setSuccess(true);
        setTimeout(() => {
          navigate('/inbox');
        }, 2000);
      } else {
        setError(result.error || 'Failed to send letter');
      }
    } catch (err) {
      setError('Something went wrong. Please try again.');
    } finally {
      setIsSending(false);
    }
  };

  if (success) {
    return (
      <div className="compose-page">
        <div className="compose-container success-container">
          <div className="success-animation">✉️</div>
          <h2>Letter Sent! 💕</h2>
          <p>Your letter is on its way to {recipient.displayName}!</p>
          <p className="redirect-text">Redirecting to inbox...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="compose-page">
      <div className="compose-container">
        <div className="compose-header">
          <button onClick={() => navigate(-1)} className="btn-back">
            ← Back
          </button>
          <h1>✉️ Write a Letter</h1>
        </div>

        {/* Recipient Selection */}
        <div className="compose-section">
          <h3>To:</h3>
          {connections.length === 1 ? (
            <div className="recipient-single">
              <span className="recipient-emoji">{recipient?.avatarEmoji}</span>
              <span className="recipient-name">{recipient?.displayName}</span>
            </div>
          ) : (
            <div className="recipient-options">
              {connections.map(conn => (
                <button
                  key={conn.id}
                  className={`recipient-option ${recipient?.id === conn.connectedUser?.id ? 'selected' : ''}`}
                  onClick={() => handleSelectRecipient(conn.connectedUser)}
                >
                  <span className="recipient-emoji">{conn.connectedUser?.avatarEmoji}</span>
                  <span className="recipient-name">{conn.connectedUser?.displayName}</span>
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Letter Type Selection */}
        <div className="compose-section">
          <h3>Type of Letter:</h3>
          <div className="letter-type-options">
            <button
              className={`type-option ${letterType === 'text' ? 'selected' : ''}`}
              onClick={() => setLetterType('text')}
            >
              <span className="type-icon">📝</span>
              <span className="type-label">Text Letter</span>
            </button>
            <button
              className={`type-option ${letterType === 'drawing' ? 'selected' : ''}`}
              onClick={() => setLetterType('drawing')}
            >
              <span className="type-icon">🎨</span>
              <span className="type-label">Drawing</span>
            </button>
          </div>
        </div>

        {/* Letter Content */}
        <div className="compose-section content-section">
          {letterType === 'text' ? (
            <>
              <h3>Your Message:</h3>
              <textarea
                className="letter-textarea"
                placeholder="Write your letter here... Share a story, ask a question, or just say hello! 💕"
                value={letterContent}
                onChange={(e) => setLetterContent(e.target.value)}
                maxLength={2000}
              />
              <div className="char-count">
                {letterContent.length} / 2000 characters
              </div>
            </>
          ) : (
            <>
              <h3>Draw Something:</h3>
              <div className="drawing-tools">
                <div className="color-picker">
                  <button className="color-btn black" onClick={() => setColor('#333')} title="Black"></button>
                  <button className="color-btn red" onClick={() => setColor('#e53e3e')} title="Red"></button>
                  <button className="color-btn blue" onClick={() => setColor('#3182ce')} title="Blue"></button>
                  <button className="color-btn green" onClick={() => setColor('#38a169')} title="Green"></button>
                  <button className="color-btn purple" onClick={() => setColor('#805ad5')} title="Purple"></button>
                  <button className="color-btn orange" onClick={() => setColor('#dd6b20')} title="Orange"></button>
                </div>
                <button className="clear-btn" onClick={clearCanvas}>🗑️ Clear</button>
              </div>
              <canvas
                ref={canvasRef}
                className="drawing-canvas"
                onMouseDown={startDrawing}
                onMouseMove={draw}
                onMouseUp={stopDrawing}
                onMouseLeave={stopDrawing}
              />
            </>
          )}
        </div>

        {/* Prompts/Ideas */}
        <div className="compose-section prompts-section">
          <h4>💡 Ideas for your letter:</h4>
          <div className="prompts">
            <span className="prompt" onClick={() => setLetterContent(letterContent + "What's your favorite memory from when you were young? ")}>
              Ask about memories
            </span>
            <span className="prompt" onClick={() => setLetterContent(letterContent + "Today I learned something new: ")}>
              Share something new
            </span>
            <span className="prompt" onClick={() => setLetterContent(letterContent + "I hope you're having a wonderful day! ")}>
              Send good wishes
            </span>
            <span className="prompt" onClick={() => setLetterContent(letterContent + "Let me tell you about my favorite hobby: ")}>
              Share a hobby
            </span>
          </div>
        </div>

        {error && <div className="error-message">{error}</div>}

        {/* Send Button */}
        <div className="compose-actions">
          <button
            className="btn-send"
            onClick={handleSend}
            disabled={isSending || !recipient}
          >
            {isSending ? '📤 Sending...' : '📬 Send Letter'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default ComposeLetter;
