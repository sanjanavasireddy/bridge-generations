import React from 'react';
import { Link } from 'react-router-dom';
import './Footer.css';

const Footer = () => {
  return (
    <footer className="footer" role="contentinfo">
      <div className="footer-container container">
        <div className="footer-main">
          <div className="footer-brand">
            <Link to="/" className="footer-logo">
              <span aria-hidden="true">🌉</span>
              <span>BridgeGenerations</span>
            </Link>
            <p className="footer-tagline">
              Connecting generations through letters of love
            </p>
          </div>
          
          <div className="footer-links">
            <div className="footer-section">
              <h4>Quick Links</h4>
              <ul>
                <li><Link to="/about">About Us</Link></li>
                <li><Link to="/campaigns">Campaigns</Link></li>
                <li><Link to="/donate">Donate</Link></li>
              </ul>
            </div>
            
            <div className="footer-section">
              <h4>For Partners</h4>
              <ul>
                <li><Link to="/about#how-it-works">How It Works</Link></li>
                <li><Link to="/about#partner">Partner With Us</Link></li>
                <li><Link to="/about#faq">FAQ</Link></li>
              </ul>
            </div>
            
            <div className="footer-section">
              <h4>Legal</h4>
              <ul>
                <li><Link to="/privacy">Privacy Policy</Link></li>
                <li><Link to="/terms">Terms of Service</Link></li>
                <li><Link to="/safety">Child Safety</Link></li>
              </ul>
            </div>
          </div>
        </div>
        
        <div className="footer-bottom">
          <p>
            © {new Date().getFullYear()} BridgeGenerations. Made with ❤️ for connecting hearts across generations.
          </p>
          <p className="footer-mission">
            A social impact initiative for NGOs, built with privacy and safety first.
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
