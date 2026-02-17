import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Home.css';

const Home = () => {
  const { isAuthenticated } = useAuth();

  return (
    <div className="home">
      {/* Hero Section */}
      <section className="hero" aria-labelledby="hero-title">
        <div className="container">
          <div className="hero-content">
            <h1 id="hero-title" className="hero-title">
              Connecting Hearts Across Generations
            </h1>
            <p className="hero-subtitle">
              BridgeGenerations creates meaningful connections between elderly people 
              in old-age homes and children in orphanages through letters, stories, 
              and voice messages.
            </p>
            <div className="hero-actions">
              {isAuthenticated ? (
                <>
                  <Link to="/compose" className="btn btn-primary btn-lg">
                    ✉️ Write a Letter
                  </Link>
                  <Link to="/inbox" className="btn btn-secondary btn-lg">
                    📬 View My Letters
                  </Link>
                </>
              ) : (
                <>
                  <Link to="/register" className="btn btn-primary btn-lg">
                    🌟 Register Now
                  </Link>
                  <Link to="/login" className="btn btn-secondary btn-lg">
                    Sign In
                  </Link>
                </>
              )}
            </div>
          </div>
          <div className="hero-visual" aria-hidden="true">
            <div className="hero-illustration">
              <span className="illustration-emoji">👴</span>
              <span className="illustration-heart">💌</span>
              <span className="illustration-emoji">👧</span>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="how-it-works" aria-labelledby="how-title">
        <div className="container">
          <h2 id="how-title" className="section-title text-center">
            How It Works
          </h2>
          <div className="steps">
            <article className="step">
              <div className="step-icon" aria-hidden="true">📝</div>
              <h3>Register</h3>
              <p>
                Sign up as an Elder, Child, or Admin. Share your hobbies 
                and interests to find your perfect match.
              </p>
            </article>
            <article className="step">
              <div className="step-icon" aria-hidden="true">🤝</div>
              <h3>Get Connected</h3>
              <p>
                Our admins carefully pair elders with children based on 
                shared hobbies and interests.
              </p>
            </article>
            <article className="step">
              <div className="step-icon" aria-hidden="true">✉️</div>
              <h3>Exchange Letters</h3>
              <p>
                Send letters, share stories, drawings, and voice 
                notes with your new friend.
              </p>
            </article>
            <article className="step">
              <div className="step-icon" aria-hidden="true">💝</div>
              <h3>Build Bonds</h3>
              <p>
                Lasting friendships form as grandparents share wisdom 
                and children share joy.
              </p>
            </article>
          </div>
        </div>
      </section>

      {/* Impact Stats */}
      <section className="impact" aria-labelledby="impact-title">
        <div className="container">
          <h2 id="impact-title" className="section-title text-center">
            Our Impact
          </h2>
          <div className="stats">
            <div className="stat">
              <span className="stat-number">500+</span>
              <span className="stat-label">Letters Exchanged</span>
            </div>
            <div className="stat">
              <span className="stat-number">50+</span>
              <span className="stat-label">Partner Organizations</span>
            </div>
            <div className="stat">
              <span className="stat-number">200+</span>
              <span className="stat-label">Happy Participants</span>
            </div>
            <div className="stat">
              <span className="stat-number">∞</span>
              <span className="stat-label">Smiles Shared</span>
            </div>
          </div>
        </div>
      </section>

      {/* Featured Testimonial */}
      <section className="testimonial" aria-labelledby="testimonial-title">
        <div className="container">
          <h2 id="testimonial-title" className="sr-only">Testimonials</h2>
          <blockquote className="testimonial-quote">
            <p>
              "Receiving letters from little Priya has given me so much joy. 
              It feels like having a grandchild who actually wants to hear my stories!"
            </p>
            <footer>
              <cite>— Grandma Lakshmi, 78</cite>
              <span className="testimonial-org">Sunshine Old Age Home, Mumbai</span>
            </footer>
          </blockquote>
        </div>
      </section>

      {/* CTA Section */}
      <section className="cta" aria-labelledby="cta-title">
        <div className="container text-center">
          <h2 id="cta-title">Ready to Make a Difference?</h2>
          <p>
            Whether you're an NGO, a donor, or a volunteer, there's a place 
            for you in our community.
          </p>
          <div className="cta-actions">
            <Link to="/about#partner" className="btn btn-primary btn-lg">
              Partner With Us
            </Link>
            <Link to="/donate" className="btn btn-warm btn-lg">
              ❤️ Donate Now
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Home;
