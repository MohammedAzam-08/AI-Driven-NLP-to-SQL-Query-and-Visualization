import React from 'react';
import './HomePage.css';
import { Link } from 'react-router-dom';

function HomePage() {
  return (
    <div style={{ minHeight: "100vh" }}>
      {/* Navbar */}
      <header className="header">
        <div className="logo">AI Query</div>
        <ul className="nav-links">
          <li><Link to="/">Home</Link></li>
          <li><Link to="/features">Features</Link></li>
          <li><Link to="/faq">FAQ</Link></li>
          <li><Link to="/dashboard">Dashboard</Link></li>
        </ul>
      </header>

      {/* Hero Section with limited background image and opacity */}
      <section className="hero">
        <div
          className="limited-overlay-section hero-bg"
          style={{
            position: "relative",
            overflow: "hidden",
            background: "url('/images/background.jpg') no-repeat center center fixed",
            backgroundSize: "cover",
            borderRadius: "18px"
          }}
        >
          <div className="hero-content" style={{ position: "relative", zIndex: 1 }}>
            <h1>Convert Natural Language to SQL Instantly</h1>
            <p>Leverage AI to simplify your data queries and boost productivity.</p>
            <Link to="/dashboard" className="cta-button">Try Now</Link>
          </div>
          {/* Overlay for opacity */}
          <div
            style={{
              position: "absolute",
              inset: 0,
              background: "rgba(0,0,0,0.65)",
              borderRadius: "18px",
              zIndex: 0
            }}
          />
        </div>
      </section>

      {/* Features Section */}
      <section className="features-section">
        <div className="limited-overlay-section">
          <h2 className="section-title">Features</h2>
          <div className="features">
            <div className="feature-card">
              <h3>Natural Language Processing</h3>
              <p>Understand user queries using advanced NLP models.</p>
            </div>
            <div className="feature-card">
              <h3>Smart SQL Generation</h3>
              <p>Automatically generate optimized SQL queries from plain English.</p>
            </div>
            <div className="feature-card">
              <h3>Visual Data Insights</h3>
              <p>Visualize results instantly with beautiful, interactive graphs.</p>
            </div>
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section className="faq-section">
        <div className="limited-overlay-section">
          <h2 className="section-title">Frequently Asked Questions</h2>
          <div className="faq">
            <div className="faq-question">How does the system understand queries?</div>
            <div className="faq-answer">It uses a transformer-based NLP model trained on SQL datasets.</div>
            
            <div className="faq-question">Is coding knowledge required?</div>
            <div className="faq-answer">Not at all! Just type your question in English and get SQL + visualization.</div>

            <div className="faq-question">Can I export results?</div>
            <div className="faq-answer">Yes, you can download results in CSV or image formats.</div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="footer">
        <p>&copy; {new Date().getFullYear()} AI Query Platform. All rights reserved.</p>
      </footer>
    </div>
  );
}

export default HomePage;
