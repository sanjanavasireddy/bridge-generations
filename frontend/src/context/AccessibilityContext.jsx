import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';

const AccessibilityContext = createContext(null);

export const useAccessibility = () => {
  const context = useContext(AccessibilityContext);
  if (!context) {
    throw new Error('useAccessibility must be used within an AccessibilityProvider');
  }
  return context;
};

export const AccessibilityProvider = ({ children }) => {
  // Load saved preferences or use defaults
  const [fontSize, setFontSize] = useState(() => {
    return localStorage.getItem('fontSize') || 'medium';
  });
  
  const [highContrast, setHighContrast] = useState(() => {
    return localStorage.getItem('highContrast') === 'true';
  });
  
  const [reduceMotion, setReduceMotion] = useState(() => {
    // Check system preference first
    const systemPrefers = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const saved = localStorage.getItem('reduceMotion');
    return saved !== null ? saved === 'true' : systemPrefers;
  });
  
  const [textToSpeech, setTextToSpeech] = useState(() => {
    return localStorage.getItem('textToSpeech') === 'true';
  });

  // Persist preferences
  useEffect(() => {
    localStorage.setItem('fontSize', fontSize);
  }, [fontSize]);

  useEffect(() => {
    localStorage.setItem('highContrast', highContrast.toString());
  }, [highContrast]);

  useEffect(() => {
    localStorage.setItem('reduceMotion', reduceMotion.toString());
  }, [reduceMotion]);

  useEffect(() => {
    localStorage.setItem('textToSpeech', textToSpeech.toString());
  }, [textToSpeech]);

  // Text-to-speech functionality
  const speak = useCallback((text) => {
    if (!textToSpeech || !window.speechSynthesis) return;
    
    // Cancel any ongoing speech
    window.speechSynthesis.cancel();
    
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.9; // Slightly slower for elderly users
    utterance.pitch = 1;
    utterance.volume = 1;
    
    window.speechSynthesis.speak(utterance);
  }, [textToSpeech]);

  const stopSpeaking = useCallback(() => {
    if (window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }
  }, []);

  // Font size controls
  const fontSizes = ['small', 'medium', 'large', 'extra-large'];
  
  const increaseFontSize = useCallback(() => {
    const currentIndex = fontSizes.indexOf(fontSize);
    if (currentIndex < fontSizes.length - 1) {
      setFontSize(fontSizes[currentIndex + 1]);
    }
  }, [fontSize]);

  const decreaseFontSize = useCallback(() => {
    const currentIndex = fontSizes.indexOf(fontSize);
    if (currentIndex > 0) {
      setFontSize(fontSizes[currentIndex - 1]);
    }
  }, [fontSize]);

  const resetPreferences = useCallback(() => {
    setFontSize('medium');
    setHighContrast(false);
    setReduceMotion(false);
    setTextToSpeech(false);
  }, []);

  const value = {
    // Settings
    fontSize,
    setFontSize,
    highContrast,
    setHighContrast,
    reduceMotion,
    setReduceMotion,
    textToSpeech,
    setTextToSpeech,
    
    // Actions
    speak,
    stopSpeaking,
    increaseFontSize,
    decreaseFontSize,
    resetPreferences,
    
    // Utilities
    fontSizes,
  };

  return (
    <AccessibilityContext.Provider value={value}>
      {children}
    </AccessibilityContext.Provider>
  );
};

export default AccessibilityContext;
