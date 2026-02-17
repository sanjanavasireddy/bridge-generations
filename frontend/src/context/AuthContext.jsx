import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext(null);

// Available hobbies for selection
export const HOBBIES = [
  { id: 'reading', label: '📚 Reading & Stories', emoji: '📚' },
  { id: 'art', label: '🎨 Art & Drawing', emoji: '🎨' },
  { id: 'music', label: '🎵 Music', emoji: '🎵' },
  { id: 'gardening', label: '🌱 Gardening', emoji: '🌱' },
  { id: 'cooking', label: '🍳 Cooking & Recipes', emoji: '🍳' },
  { id: 'games', label: '🎮 Games & Puzzles', emoji: '🎮' },
  { id: 'travel', label: '✈️ Travel Stories', emoji: '✈️' },
  { id: 'animals', label: '🐾 Animals & Pets', emoji: '🐾' },
  { id: 'sports', label: '⚽ Sports', emoji: '⚽' },
  { id: 'movies', label: '🎬 Movies & TV', emoji: '🎬' },
  { id: 'crafts', label: '🧶 Crafts & Knitting', emoji: '🧶' },
  { id: 'nature', label: '🌲 Nature & Outdoors', emoji: '🌲' },
];

// Initial seed data - one admin to start
const INITIAL_USERS = [
  {
    id: 'admin-1',
    email: 'admin@bridgegen.com',
    password: 'admin123',
    displayName: 'Admin',
    role: 'admin',
    avatarEmoji: '👨‍💼',
    hobbies: [],
    createdAt: new Date().toISOString(),
  }
];

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [users, setUsers] = useState([]);
  const [connections, setConnections] = useState([]);
  const [letters, setLetters] = useState([]);
  const [loading, setLoading] = useState(true);

  // Load data from localStorage on mount
  useEffect(() => {
    const savedUser = localStorage.getItem('bridgeGen_currentUser');
    const savedUsers = localStorage.getItem('bridgeGen_users');
    const savedConnections = localStorage.getItem('bridgeGen_connections');
    const savedLetters = localStorage.getItem('bridgeGen_letters');

    if (savedUser) {
      setUser(JSON.parse(savedUser));
    }
    
    if (savedUsers) {
      setUsers(JSON.parse(savedUsers));
    } else {
      // Initialize with seed data
      setUsers(INITIAL_USERS);
      localStorage.setItem('bridgeGen_users', JSON.stringify(INITIAL_USERS));
    }

    if (savedConnections) {
      setConnections(JSON.parse(savedConnections));
    }

    if (savedLetters) {
      setLetters(JSON.parse(savedLetters));
    }

    setLoading(false);
  }, []);

  // Save users to localStorage when changed
  useEffect(() => {
    if (users.length > 0) {
      localStorage.setItem('bridgeGen_users', JSON.stringify(users));
    }
  }, [users]);

  // Save connections to localStorage when changed
  useEffect(() => {
    localStorage.setItem('bridgeGen_connections', JSON.stringify(connections));
  }, [connections]);

  // Save letters to localStorage when changed
  useEffect(() => {
    localStorage.setItem('bridgeGen_letters', JSON.stringify(letters));
  }, [letters]);

  // Register new user
  const register = async (userData) => {
    // Check if email already exists
    const existingUser = users.find(u => u.email === userData.email);
    if (existingUser) {
      return { success: false, error: 'Email already registered' };
    }

    const avatarEmojis = {
      elderly: ['👵', '👴', '🧓'],
      child: ['👧', '👦', '🧒'],
      admin: ['👨‍💼', '👩‍💼']
    };

    const roleEmojis = avatarEmojis[userData.role] || ['👤'];
    const randomEmoji = roleEmojis[Math.floor(Math.random() * roleEmojis.length)];

    const newUser = {
      id: `${userData.role}-${Date.now()}`,
      email: userData.email,
      password: userData.password,
      displayName: userData.displayName,
      role: userData.role,
      age: userData.age,
      hobbies: userData.hobbies || [],
      avatarEmoji: randomEmoji,
      createdAt: new Date().toISOString(),
    };

    const updatedUsers = [...users, newUser];
    setUsers(updatedUsers);

    // Auto-login after registration
    const { password: _, ...userWithoutPassword } = newUser;
    setUser(userWithoutPassword);
    localStorage.setItem('bridgeGen_currentUser', JSON.stringify(userWithoutPassword));

    return { success: true, user: userWithoutPassword };
  };

  // Login
  const login = async (email, password) => {
    const foundUser = users.find(
      u => u.email === email && u.password === password
    );

    if (foundUser) {
      const { password: _, ...userWithoutPassword } = foundUser;
      setUser(userWithoutPassword);
      localStorage.setItem('bridgeGen_currentUser', JSON.stringify(userWithoutPassword));
      return { success: true, user: userWithoutPassword };
    }
    
    return { success: false, error: 'Invalid email or password' };
  };

  // Logout
  const logout = () => {
    setUser(null);
    localStorage.removeItem('bridgeGen_currentUser');
  };

  // Get all users (admin only)
  const getAllUsers = () => {
    return users.filter(u => u.role !== 'admin');
  };

  // Get users by role
  const getUsersByRole = (role) => {
    return users.filter(u => u.role === role);
  };

  // Get unconnected users
  const getUnconnectedUsers = (role) => {
    const connectedIds = connections.flatMap(c => [c.elderId, c.childId]);
    return users.filter(u => u.role === role && !connectedIds.includes(u.id));
  };

  // Create connection between elder and child (admin only)
  const createConnection = (elderId, childId) => {
    // Check if connection already exists
    const existingConnection = connections.find(
      c => c.elderId === elderId && c.childId === childId
    );
    if (existingConnection) {
      return { success: false, error: 'Connection already exists' };
    }

    const elder = users.find(u => u.id === elderId);
    const child = users.find(u => u.id === childId);

    if (!elder || !child) {
      return { success: false, error: 'User not found' };
    }

    const newConnection = {
      id: `conn-${Date.now()}`,
      elderId,
      childId,
      elderName: elder.displayName,
      childName: child.displayName,
      elderEmoji: elder.avatarEmoji,
      childEmoji: child.avatarEmoji,
      sharedHobbies: elder.hobbies.filter(h => child.hobbies.includes(h)),
      createdAt: new Date().toISOString(),
    };

    setConnections([...connections, newConnection]);
    return { success: true, connection: newConnection };
  };

  // Remove connection (admin only)
  const removeConnection = (connectionId) => {
    setConnections(connections.filter(c => c.id !== connectionId));
    return { success: true };
  };

  // Get connections for a user
  const getUserConnections = (userId) => {
    return connections.filter(c => c.elderId === userId || c.childId === userId);
  };

  // Get connected users for current user
  const getMyConnections = () => {
    if (!user) return [];
    
    const myConnections = connections.filter(
      c => c.elderId === user.id || c.childId === user.id
    );

    return myConnections.map(conn => {
      const isElder = user.role === 'elderly';
      const connectedUserId = isElder ? conn.childId : conn.elderId;
      const connectedUser = users.find(u => u.id === connectedUserId);
      
      return {
        ...conn,
        connectedUser: connectedUser ? {
          id: connectedUser.id,
          displayName: connectedUser.displayName,
          avatarEmoji: connectedUser.avatarEmoji,
          hobbies: connectedUser.hobbies,
        } : null
      };
    }).filter(conn => conn.connectedUser !== null);
  };

  // Send a letter
  const sendLetter = (recipientId, content, type = 'text') => {
    if (!user) return { success: false, error: 'Not logged in' };

    // Check if connected
    const isConnected = connections.some(
      c => (c.elderId === user.id && c.childId === recipientId) ||
           (c.childId === user.id && c.elderId === recipientId)
    );

    if (!isConnected && user.role !== 'admin') {
      return { success: false, error: 'Not connected to this user' };
    }

    const recipient = users.find(u => u.id === recipientId);
    if (!recipient) {
      return { success: false, error: 'Recipient not found' };
    }

    const newLetter = {
      id: `letter-${Date.now()}`,
      senderId: user.id,
      senderName: user.displayName,
      senderEmoji: user.avatarEmoji,
      recipientId,
      recipientName: recipient.displayName,
      content,
      type,
      status: 'delivered',
      createdAt: new Date().toISOString(),
      read: false,
    };

    setLetters([...letters, newLetter]);
    return { success: true, letter: newLetter };
  };

  // Get letters for current user
  const getMyLetters = () => {
    if (!user) return { received: [], sent: [] };
    
    return {
      received: letters.filter(l => l.recipientId === user.id),
      sent: letters.filter(l => l.senderId === user.id),
    };
  };

  // Get conversation with a specific user
  const getConversation = (otherUserId) => {
    if (!user) return [];
    
    return letters
      .filter(l => 
        (l.senderId === user.id && l.recipientId === otherUserId) ||
        (l.recipientId === user.id && l.senderId === otherUserId)
      )
      .sort((a, b) => new Date(a.createdAt) - new Date(b.createdAt));
  };

  // Mark letter as read
  const markLetterRead = (letterId) => {
    setLetters(letters.map(l => 
      l.id === letterId ? { ...l, read: true } : l
    ));
  };

  const isAuthenticated = !!user;
  const isElderly = user?.role === 'elderly';
  const isChild = user?.role === 'child';
  const isAdmin = user?.role === 'admin';

  return (
    <AuthContext.Provider value={{
      user,
      users,
      connections,
      loading,
      register,
      login,
      logout,
      isAuthenticated,
      isElderly,
      isChild,
      isAdmin,
      getAllUsers,
      getUsersByRole,
      getUnconnectedUsers,
      createConnection,
      removeConnection,
      getUserConnections,
      getMyConnections,
      sendLetter,
      getMyLetters,
      getConversation,
      markLetterRead,
      HOBBIES,
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
