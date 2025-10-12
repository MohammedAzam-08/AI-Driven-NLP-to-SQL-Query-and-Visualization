/**
 * Query Input Component
 * Handles natural language query input and execution
 */
import React, { useState } from 'react';
import queryService from '../../services/queryService';
import { useDatabase } from '../../hooks/useDatabase';
import './QueryInput.css';

const QueryInput = ({ onQueryResult, onQueryError }) => {
  const { isConnected, currentDatabase } = useDatabase();
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [suggestions] = useState([
    "Show me all records from the users table",
    "How many orders were placed last month?",
    "Find customers with the highest purchases",
    "List all products in the electronics category",
    "What are the top 5 selling products?",
    "Show me users who registered this year"
  ]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!query.trim()) {
      alert('Please enter a query');
      return;
    }

    if (!isConnected) {
      alert('Please connect to a database first');
      return;
    }

    setLoading(true);

    try {
      const response = await queryService.executeNlpQuery(query);
      
      if (response.success) {
        onQueryResult({
          naturalQuery: query,
          sqlQuery: response.sql_query,
          explanation: response.explanation,
          confidence: response.confidence,
          result: response.result
        });
        
        // Clear the input after successful query
        setQuery('');
      } else {
        onQueryError(response.error || 'Query execution failed');
      }
    } catch (error) {
      onQueryError(error.message || 'An error occurred while executing the query');
    } finally {
      setLoading(false);
    }
  };

  const handleSuggestionClick = (suggestion) => {
    setQuery(suggestion);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
      handleSubmit(e);
    }
  };

  return (
    <div className="query-input">
      <div className="query-input-header">
        <h3>Ask a Question</h3>
        {currentDatabase && (
          <span className="current-database">
            Connected to: <strong>{currentDatabase}</strong>
          </span>
        )}
      </div>

      <form onSubmit={handleSubmit} className="query-form">
        <div className="input-container">
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your question in natural language... (e.g., 'Show me all users who registered last month')"
            disabled={!isConnected || loading}
            rows={3}
            className="query-textarea"
          />
          <button
            type="submit"
            disabled={!isConnected || loading || !query.trim()}
            className="submit-button"
          >
            {loading ? 'Processing...' : 'Ask Question'}
          </button>
        </div>
        
        {!isConnected && (
          <p className="connection-warning">
            Please connect to a database to start asking questions.
          </p>
        )}
        
        <div className="query-tips">
          <small>
            💡 Tip: Use natural language like "Show me", "How many", "Find all", etc. 
            Press Ctrl/Cmd + Enter to submit quickly.
          </small>
        </div>
      </form>

      <div className="query-suggestions">
        <h4>Example Questions:</h4>
        <div className="suggestions-grid">
          {suggestions.map((suggestion, index) => (
            <button
              key={index}
              onClick={() => handleSuggestionClick(suggestion)}
              disabled={!isConnected || loading}
              className="suggestion-button"
              title="Click to use this example"
            >
              {suggestion}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default QueryInput;
