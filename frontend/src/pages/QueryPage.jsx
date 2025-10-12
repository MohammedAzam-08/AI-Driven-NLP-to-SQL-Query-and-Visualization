/**
 * Query Page Component
 * Main interface for executing NLP queries
 */
import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDatabase } from '../hooks/useDatabase';
import DatabaseConnection from '../components/database/DatabaseConnection';
import QueryInput from '../components/query/QueryInput';
import QueryResults from '../components/query/QueryResults';
import Header from '../components/common/Header';
import './QueryPage.css';

const QueryPage = () => {
  const navigate = useNavigate();
  const { isConnected, currentDatabase, getConnectionStatus } = useDatabase();
  const [queryResult, setQueryResult] = useState(null);
  const [queryError, setQueryError] = useState(null);
  const [showConnection, setShowConnection] = useState(false);

  useEffect(() => {
    // Check connection status on component mount
    getConnectionStatus();
  }, [getConnectionStatus]);

  const handleQueryResult = (result) => {
    setQueryResult(result);
    setQueryError(null);
  };

  const handleQueryError = (error) => {
    setQueryError(error);
    setQueryResult(null);
  };

  const handleConnectionSuccess = (database) => {
    setShowConnection(false);
    console.log(`Successfully connected to ${database}`);
  };

  const clearResults = () => {
    setQueryResult(null);
    setQueryError(null);
  };

  return (
    <div className="query-page">
      <Header />
      
      <main className="main-content">
        <div className="page-header">
          <h1>AI-Powered Database Queries</h1>
          <p>Ask questions in natural language and get instant SQL results</p>
        </div>

        {!isConnected ? (
          <div className="connection-section">
            <div className="connection-prompt">
              <h2>Connect to Database</h2>
              <p>To start asking questions, please connect to your database first.</p>
              <button 
                onClick={() => setShowConnection(true)}
                className="btn btn-primary"
              >
                Connect to Database
              </button>
            </div>
            
            {showConnection && (
              <div className="connection-modal">
                <div className="modal-backdrop" onClick={() => setShowConnection(false)} />
                <div className="modal-content">
                  <button 
                    className="modal-close"
                    onClick={() => setShowConnection(false)}
                  >
                    ×
                  </button>
                  <DatabaseConnection onConnectionSuccess={handleConnectionSuccess} />
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="query-section">
            <div className="connection-status">
              <span className="status-indicator connected">●</span>
              Connected to <strong>{currentDatabase}</strong>
              <button 
                onClick={() => setShowConnection(true)}
                className="btn btn-secondary btn-sm"
              >
                Change Database
              </button>
            </div>

            <QueryInput 
              onQueryResult={handleQueryResult}
              onQueryError={handleQueryError}
            />

            {(queryResult || queryError) && (
              <div className="results-section">
                <div className="results-header">
                  <h3>Query Results</h3>
                  <button onClick={clearResults} className="btn btn-secondary btn-sm">
                    Clear Results
                  </button>
                </div>

                {queryError && (
                  <div className="error-result">
                    <h4>Error</h4>
                    <p>{queryError}</p>
                  </div>
                )}

                {queryResult && (
                  <QueryResults result={queryResult} />
                )}
              </div>
            )}

            {showConnection && (
              <div className="connection-modal">
                <div className="modal-backdrop" onClick={() => setShowConnection(false)} />
                <div className="modal-content">
                  <button 
                    className="modal-close"
                    onClick={() => setShowConnection(false)}
                  >
                    ×
                  </button>
                  <DatabaseConnection onConnectionSuccess={handleConnectionSuccess} />
                </div>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
};

export default QueryPage;
