import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import { useAccessibility } from './context/AccessibilityContext';

// Layout components
import Header from './components/layout/Header';
import Footer from './components/layout/Footer';

// Pages
import Home from './pages/Home';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import Inbox from './pages/Inbox';
import ComposeLetter from './pages/ComposeLetter';
import ViewLetter from './pages/ViewLetter';
import Campaigns from './pages/Campaigns';
import Profile from './pages/Profile';
import Donate from './pages/Donate';
import About from './pages/About';

// Admin pages
import AdminDashboard from './pages/admin/AdminDashboard';
import Moderation from './pages/admin/Moderation';

// Protected route component
const ProtectedRoute = ({ children, allowedRoles = [] }) => {
  const { user, isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="loading-screen" role="status" aria-label="Loading">
        <div className="loading-spinner"></div>
        <p>Loading...</p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles.length > 0 && !allowedRoles.includes(user?.role)) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
};

function App() {
  const { fontSize, highContrast, reduceMotion } = useAccessibility();

  return (
    <div 
      className="app"
      data-font-size={fontSize}
      data-high-contrast={highContrast}
      data-reduce-motion={reduceMotion}
    >
      <Header />
      
      <main id="main-content" tabIndex="-1">
        <Routes>
          {/* Public routes */}
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/about" element={<About />} />
          <Route path="/donate" element={<Donate />} />
          <Route path="/campaigns" element={<Campaigns />} />

          {/* Protected routes - all authenticated users */}
          <Route path="/dashboard" element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          } />
          
          <Route path="/inbox" element={
            <ProtectedRoute>
              <Inbox />
            </ProtectedRoute>
          } />
          
          <Route path="/compose" element={
            <ProtectedRoute>
              <ComposeLetter />
            </ProtectedRoute>
          } />
          
          <Route path="/letter/:id" element={
            <ProtectedRoute>
              <ViewLetter />
            </ProtectedRoute>
          } />
          
          <Route path="/profile" element={
            <ProtectedRoute>
              <Profile />
            </ProtectedRoute>
          } />

          {/* Admin routes */}
          <Route path="/admin" element={
            <ProtectedRoute allowedRoles={['admin', 'volunteer']}>
              <AdminDashboard />
            </ProtectedRoute>
          } />
          
          <Route path="/admin/moderation" element={
            <ProtectedRoute allowedRoles={['admin', 'volunteer']}>
              <Moderation />
            </ProtectedRoute>
          } />

          {/* 404 */}
          <Route path="*" element={
            <div className="container text-center mt-xl">
              <h1>Page Not Found</h1>
              <p>The page you're looking for doesn't exist.</p>
            </div>
          } />
        </Routes>
      </main>
      
      <Footer />
    </div>
  );
}

export default App;
