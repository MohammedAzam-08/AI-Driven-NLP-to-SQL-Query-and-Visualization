/**
 * Database Connection Component
 * Allows users to configure and test database connections
 */
import React, { useState } from 'react';
import { useDatabase } from '../../hooks/useDatabase';
import './DatabaseConnection.css';

const DatabaseConnection = ({ onConnectionSuccess }) => {
  const { testConnection, connectToDatabase, loading, error, clearError } = useDatabase();
  
  const [config, setConfig] = useState({
    host: 'localhost',
    port: 3306,
    username: 'root',
    password: '',
    database: ''
  });
  
  const [availableDatabases, setAvailableDatabases] = useState([]);
  const [connectionTested, setConnectionTested] = useState(false);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setConfig(prev => ({
      ...prev,
      [name]: value
    }));
    
    // Reset connection test status when config changes
    if (connectionTested) {
      setConnectionTested(false);
      setAvailableDatabases([]);
    }
  };

  const handleTestConnection = async (e) => {
    e.preventDefault();
    clearError();
    
    const testConfig = {
      host: config.host,
      port: parseInt(config.port),
      username: config.username,
      password: config.password
    };
    
    const result = await testConnection(testConfig);
    
    if (result.success) {
      setAvailableDatabases(result.databases);
      setConnectionTested(true);
    }
  };

  const handleConnect = async (selectedDatabase) => {
    clearError();
    
    const connectionConfig = {
      ...config,
      port: parseInt(config.port),
      database: selectedDatabase
    };
    
    const result = await connectToDatabase(connectionConfig);
    
    if (result.success && onConnectionSuccess) {
      onConnectionSuccess(selectedDatabase);
    }
  };

  const handleDirectConnect = async (e) => {
    e.preventDefault();
    if (!config.database) {
      alert('Please specify a database name or test connection first to select from available databases.');
      return;
    }
    
    await handleConnect(config.database);
  };

  return (
    <div className="database-connection">
      <div className="connection-form-container">
        <h2>Database Connection</h2>
        
        <form onSubmit={connectionTested ? handleDirectConnect : handleTestConnection}>
          <div className="form-group">
            <label htmlFor="host">Host:</label>
            <input
              type="text"
              id="host"
              name="host"
              value={config.host}
              onChange={handleInputChange}
              required
              disabled={loading}
              placeholder="localhost"
            />
          </div>
          
          <div className="form-group">
            <label htmlFor="port">Port:</label>
            <input
              type="number"
              id="port"
              name="port"
              value={config.port}
              onChange={handleInputChange}
              required
              disabled={loading}
              min="1"
              max="65535"
            />
          </div>
          
          <div className="form-group">
            <label htmlFor="username">Username:</label>
            <input
              type="text"
              id="username"
              name="username"
              value={config.username}
              onChange={handleInputChange}
              required
              disabled={loading}
              placeholder="root"
            />
          </div>
          
          <div className="form-group">
            <label htmlFor="password">Password:</label>
            <input
              type="password"
              id="password"
              name="password"
              value={config.password}
              onChange={handleInputChange}
              disabled={loading}
              placeholder="Enter password (optional)"
            />
          </div>
          
          {!connectionTested && (
            <div className="form-group">
              <label htmlFor="database">Database (optional):</label>
              <input
                type="text"
                id="database"
                name="database"
                value={config.database}
                onChange={handleInputChange}
                disabled={loading}
                placeholder="Leave empty to see available databases"
              />
            </div>
          )}
          
          <div className="form-actions">
            {!connectionTested ? (
              <button type="submit" disabled={loading} className="btn btn-primary">
                {loading ? 'Testing...' : 'Test Connection'}
              </button>
            ) : (
              <button type="submit" disabled={loading} className="btn btn-success">
                {loading ? 'Connecting...' : 'Connect to Database'}
              </button>
            )}
          </div>
        </form>
        
        {error && (
          <div className="error-message">
            <strong>Error:</strong> {error}
            <button onClick={clearError} className="error-close">×</button>
          </div>
        )}
        
        {connectionTested && availableDatabases.length > 0 && (
          <div className="available-databases">
            <h3>Available Databases</h3>
            <p>Click on a database to connect:</p>
            <div className="database-list">
              {availableDatabases.map(db => (
                <button
                  key={db}
                  onClick={() => handleConnect(db)}
                  disabled={loading}
                  className="database-item"
                >
                  {db}
                </button>
              ))}
            </div>
          </div>
        )}
        
        {connectionTested && availableDatabases.length === 0 && (
          <div className="no-databases">
            <p>No user databases found. You can create a database or connect directly by specifying a database name above.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default DatabaseConnection;
