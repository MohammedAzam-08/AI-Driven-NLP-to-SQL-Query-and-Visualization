/**
 * Main Application Component
 * AI-Driven NLP to SQL Query and Visualization
 */
import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { DatabaseProvider } from './context/DatabaseContext';
import HomePage from './pages/HomePage';
import QueryPage from './pages/QueryPage';
import AdminPage from './pages/AdminPage';
import SettingsPage from './pages/SettingsPage';
import './App.css';

function App() {
  return (
    <DatabaseProvider>
      <Router>
        <div className="App">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/query" element={<QueryPage />} />
            <Route path="/admin" element={<AdminPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Routes>
        </div>
      </Router>
    </DatabaseProvider>
  );
}

export default App;
