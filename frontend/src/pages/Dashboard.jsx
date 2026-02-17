import React, { useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { useAuth, HOBBIES } from '../context/AuthContext';
import { useAccessibility } from '../context/AccessibilityContext';
import './Dashboard.css';

// Elderly Dashboard Component
const ElderlyDashboard = ({ user, connections, sendLetter, getConversation }) => {
  const [selectedConnection, setSelectedConnection] = useState(null);
  const [letterContent, setLetterContent] = useState('');
  const [showCompose, setShowCompose] = useState(false);

  const handleSendLetter = () => {
    if (selectedConnection && letterContent.trim()) {
      sendLetter(selectedConnection.connectedUser.id, letterContent);
      setLetterContent('');
      setShowCompose(false);
      setSelectedConnection(null);
    }
  };

  return (
    <div className="dashboard-content elderly-dashboard">
      <div className="welcome-section">
        <span className="welcome-emoji">{user.avatarEmoji}</span>
        <div>
          <h1>Hello, {user.displayName}! 💕</h1>
          <p>Ready to share some wisdom and love today?</p>
        </div>
      </div>

      {connections.length === 0 ? (
        <div className="no-connections">
          <div className="no-connections-icon">⏳</div>
          <h2>Waiting for Connection</h2>
          <p>An admin will connect you with a child who shares your interests soon!</p>
          <div className="your-hobbies">
            <h4>Your Interests:</h4>
            <div className="hobby-tags">
              {user.hobbies?.map(hobbyId => {
                const hobby = HOBBIES.find(h => h.id === hobbyId);
                return hobby ? (
                  <span key={hobbyId} className="hobby-tag">{hobby.emoji} {hobby.label.replace(hobby.emoji + ' ', '')}</span>
                ) : null;
              })}
            </div>
          </div>
        </div>
      ) : (
        <>
          <div className="connections-section">
            <h2>👧 My Connected Children</h2>
            <div className="connections-grid">
              {connections.map(conn => (
                <div key={conn.id} className="connection-card">
                  <span className="connection-emoji">{conn.connectedUser.avatarEmoji}</span>
                  <h3>{conn.connectedUser.displayName}</h3>
                  <div className="shared-hobbies">
                    <span className="shared-label">Shared interests:</span>
                    {conn.sharedHobbies?.map(hobbyId => {
                      const hobby = HOBBIES.find(h => h.id === hobbyId);
                      return hobby ? <span key={hobbyId} className="mini-hobby">{hobby.emoji}</span> : null;
                    })}
                  </div>
                  <button 
                    className="write-letter-btn"
                    onClick={() => { setSelectedConnection(conn); setShowCompose(true); }}
                  >
                    ✉️ Write Letter
                  </button>
                </div>
              ))}
            </div>
          </div>

          {showCompose && selectedConnection && (
            <div className="compose-modal-overlay" onClick={() => setShowCompose(false)}>
              <div className="compose-modal" onClick={e => e.stopPropagation()}>
                <h3>Write to {selectedConnection.connectedUser.displayName}</h3>
                <textarea
                  value={letterContent}
                  onChange={(e) => setLetterContent(e.target.value)}
                  placeholder="Share a story, ask a question, or send warm wishes..."
                  rows={6}
                />
                <div className="compose-actions">
                  <button className="cancel-btn" onClick={() => setShowCompose(false)}>Cancel</button>
                  <button className="send-btn" onClick={handleSendLetter}>Send Letter ✉️</button>
                </div>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
};

// Child Dashboard Component  
const ChildDashboard = ({ user, connections, sendLetter }) => {
  const [selectedConnection, setSelectedConnection] = useState(null);
  const [letterContent, setLetterContent] = useState('');
  const [showCompose, setShowCompose] = useState(false);

  const handleSendLetter = () => {
    if (selectedConnection && letterContent.trim()) {
      sendLetter(selectedConnection.connectedUser.id, letterContent);
      setLetterContent('');
      setShowCompose(false);
      setSelectedConnection(null);
    }
  };

  return (
    <div className="dashboard-content child-dashboard">
      <div className="welcome-section child-welcome">
        <span className="welcome-emoji">{user.avatarEmoji}</span>
        <div>
          <h1>Hi, {user.displayName}! 🌟</h1>
          <p>Ready to make new friends?</p>
        </div>
      </div>

      {connections.length === 0 ? (
        <div className="no-connections">
          <div className="no-connections-icon">🎯</div>
          <h2>Finding Your Match!</h2>
          <p>An admin is finding a grandparent friend who likes the same things as you!</p>
          <div className="your-hobbies">
            <h4>Things You Like:</h4>
            <div className="hobby-tags">
              {user.hobbies?.map(hobbyId => {
                const hobby = HOBBIES.find(h => h.id === hobbyId);
                return hobby ? (
                  <span key={hobbyId} className="hobby-tag">{hobby.emoji} {hobby.label.replace(hobby.emoji + ' ', '')}</span>
                ) : null;
              })}
            </div>
          </div>
        </div>
      ) : (
        <>
          <div className="connections-section">
            <h2>👵 My Grandparent Friends</h2>
            <div className="connections-grid">
              {connections.map(conn => (
                <div key={conn.id} className="connection-card child-connection">
                  <span className="connection-emoji">{conn.connectedUser.avatarEmoji}</span>
                  <h3>{conn.connectedUser.displayName}</h3>
                  <div className="shared-hobbies">
                    <span className="shared-label">We both like:</span>
                    {conn.sharedHobbies?.map(hobbyId => {
                      const hobby = HOBBIES.find(h => h.id === hobbyId);
                      return hobby ? <span key={hobbyId} className="mini-hobby">{hobby.emoji}</span> : null;
                    })}
                  </div>
                  <button 
                    className="write-letter-btn child-btn"
                    onClick={() => { setSelectedConnection(conn); setShowCompose(true); }}
                  >
                    💌 Send Message
                  </button>
                </div>
              ))}
            </div>
          </div>

          {showCompose && selectedConnection && (
            <div className="compose-modal-overlay" onClick={() => setShowCompose(false)}>
              <div className="compose-modal child-compose" onClick={e => e.stopPropagation()}>
                <h3>Message to {selectedConnection.connectedUser.displayName}</h3>
                <textarea
                  value={letterContent}
                  onChange={(e) => setLetterContent(e.target.value)}
                  placeholder="Say hi, ask a question, or tell them about your day!"
                  rows={6}
                />
                <div className="compose-actions">
                  <button className="cancel-btn" onClick={() => setShowCompose(false)}>Cancel</button>
                  <button className="send-btn child-send" onClick={handleSendLetter}>Send! 🚀</button>
                </div>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
};

// Admin Dashboard Component
const AdminDashboard = ({ user, getAllUsers, getUsersByRole, connections, createConnection, removeConnection }) => {
  const [selectedElder, setSelectedElder] = useState(null);
  const [selectedChild, setSelectedChild] = useState(null);

  const elders = getUsersByRole('elderly');
  const children = getUsersByRole('child');
  const allUsers = getAllUsers();

  const handleConnect = () => {
    if (selectedElder && selectedChild) {
      const result = createConnection(selectedElder, selectedChild);
      if (result.success) {
        setSelectedElder(null);
        setSelectedChild(null);
        alert('Connection created successfully!');
      } else {
        alert(result.error);
      }
    }
  };

  const getSharedHobbies = (elder, child) => {
    if (!elder?.hobbies || !child?.hobbies) return [];
    return elder.hobbies.filter(h => child.hobbies.includes(h));
  };

  return (
    <div className="dashboard-content admin-dashboard">
      <div className="welcome-section admin-welcome">
        <span className="welcome-emoji">{user.avatarEmoji}</span>
        <div>
          <h1>Admin Dashboard</h1>
          <p>Manage users and create meaningful connections</p>
        </div>
      </div>

      <div className="admin-stats">
        <div className="stat-card">
          <span className="stat-number">{elders.length}</span>
          <span className="stat-label">👵 Elders</span>
        </div>
        <div className="stat-card">
          <span className="stat-number">{children.length}</span>
          <span className="stat-label">👧 Children</span>
        </div>
        <div className="stat-card">
          <span className="stat-number">{connections.length}</span>
          <span className="stat-label">🤝 Connections</span>
        </div>
        <div className="stat-card">
          <span className="stat-number">{allUsers.length}</span>
          <span className="stat-label">👥 Total Users</span>
        </div>
      </div>

      {/* Create Connection Section */}
      <div className="admin-section create-connection">
        <h2>🔗 Create New Connection</h2>
        <p>Match an elder with a child based on shared hobbies</p>
        
        <div className="connection-creator">
          <div className="select-column">
            <h4>Select Elder</h4>
            <div className="user-select-list">
              {elders.map(elder => (
                <div 
                  key={elder.id}
                  className={`user-select-item ${selectedElder === elder.id ? 'selected' : ''}`}
                  onClick={() => setSelectedElder(elder.id)}
                >
                  <span className="user-emoji">{elder.avatarEmoji}</span>
                  <div className="user-info">
                    <strong>{elder.displayName}</strong>
                    <div className="user-hobbies">
                      {elder.hobbies?.slice(0, 4).map(hId => {
                        const h = HOBBIES.find(x => x.id === hId);
                        return h ? <span key={hId}>{h.emoji}</span> : null;
                      })}
                    </div>
                  </div>
                </div>
              ))}
              {elders.length === 0 && <p className="empty-list">No elders registered yet</p>}
            </div>
          </div>

          <div className="connection-arrow">
            {selectedElder && selectedChild && (
              <div className="match-preview">
                <span>🤝</span>
                <div className="shared-preview">
                  {getSharedHobbies(
                    elders.find(e => e.id === selectedElder),
                    children.find(c => c.id === selectedChild)
                  ).map(hId => {
                    const h = HOBBIES.find(x => x.id === hId);
                    return h ? <span key={hId}>{h.emoji}</span> : null;
                  })}
                </div>
                <button className="connect-btn" onClick={handleConnect}>
                  Connect!
                </button>
              </div>
            )}
          </div>

          <div className="select-column">
            <h4>Select Child</h4>
            <div className="user-select-list">
              {children.map(child => (
                <div 
                  key={child.id}
                  className={`user-select-item ${selectedChild === child.id ? 'selected' : ''}`}
                  onClick={() => setSelectedChild(child.id)}
                >
                  <span className="user-emoji">{child.avatarEmoji}</span>
                  <div className="user-info">
                    <strong>{child.displayName}</strong>
                    <div className="user-hobbies">
                      {child.hobbies?.slice(0, 4).map(hId => {
                        const h = HOBBIES.find(x => x.id === hId);
                        return h ? <span key={hId}>{h.emoji}</span> : null;
                      })}
                    </div>
                  </div>
                </div>
              ))}
              {children.length === 0 && <p className="empty-list">No children registered yet</p>}
            </div>
          </div>
        </div>
      </div>

      {/* Existing Connections */}
      <div className="admin-section existing-connections">
        <h2>✅ Existing Connections</h2>
        {connections.length === 0 ? (
          <p className="no-data">No connections yet. Create one above!</p>
        ) : (
          <div className="connections-list">
            {connections.map(conn => (
              <div key={conn.id} className="connection-item">
                <div className="connection-pair">
                  <span className="pair-emoji">{conn.elderEmoji}</span>
                  <span className="pair-name">{conn.elderName}</span>
                  <span className="pair-arrow">↔</span>
                  <span className="pair-emoji">{conn.childEmoji}</span>
                  <span className="pair-name">{conn.childName}</span>
                </div>
                <div className="connection-hobbies">
                  {conn.sharedHobbies?.map(hId => {
                    const h = HOBBIES.find(x => x.id === hId);
                    return h ? <span key={hId} className="hobby-mini">{h.emoji}</span> : null;
                  })}
                </div>
                <button 
                  className="disconnect-btn"
                  onClick={() => {
                    if (window.confirm('Remove this connection?')) {
                      removeConnection(conn.id);
                    }
                  }}
                >
                  ✕
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* All Users */}
      <div className="admin-section all-users">
        <h2>👥 All Users</h2>
        <div className="users-table">
          <div className="table-header">
            <span>User</span>
            <span>Role</span>
            <span>Hobbies</span>
            <span>Status</span>
          </div>
          {allUsers.map(u => {
            const isConnected = connections.some(c => c.elderId === u.id || c.childId === u.id);
            return (
              <div key={u.id} className="table-row">
                <span className="user-cell">
                  <span className="cell-emoji">{u.avatarEmoji}</span>
                  {u.displayName}
                </span>
                <span className={`role-badge ${u.role}`}>
                  {u.role === 'elderly' ? '👵 Elder' : '👧 Child'}
                </span>
                <span className="hobbies-cell">
                  {u.hobbies?.slice(0, 5).map(hId => {
                    const h = HOBBIES.find(x => x.id === hId);
                    return h ? <span key={hId}>{h.emoji}</span> : null;
                  })}
                </span>
                <span className={`status-badge ${isConnected ? 'connected' : 'pending'}`}>
                  {isConnected ? '✅ Connected' : '⏳ Waiting'}
                </span>
              </div>
            );
          })}
          {allUsers.length === 0 && <p className="no-data">No users registered yet</p>}
        </div>
      </div>
    </div>
  );
};

// Main Dashboard Component
const Dashboard = () => {
  const { 
    user, 
    isAuthenticated, 
    isElderly, 
    isChild, 
    isAdmin,
    getMyConnections,
    getAllUsers,
    getUsersByRole,
    connections,
    createConnection,
    removeConnection,
    sendLetter,
    getConversation
  } = useAuth();
  const { fontSize } = useAccessibility();

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  const myConnections = getMyConnections();

  return (
    <div className="dashboard-page" style={{ fontSize: `${fontSize}rem` }}>
      {isElderly && (
        <ElderlyDashboard 
          user={user} 
          connections={myConnections}
          sendLetter={sendLetter}
          getConversation={getConversation}
        />
      )}
      {isChild && (
        <ChildDashboard 
          user={user} 
          connections={myConnections}
          sendLetter={sendLetter}
        />
      )}
      {isAdmin && (
        <AdminDashboard 
          user={user}
          getAllUsers={getAllUsers}
          getUsersByRole={getUsersByRole}
          connections={connections}
          createConnection={createConnection}
          removeConnection={removeConnection}
        />
      )}
    </div>
  );
};

export default Dashboard;
