/**
 * Database Context
 * Manages database connection state across the application
 */
import React, { createContext, useContext, useState, useCallback } from 'react';
import databaseService from '../services/databaseService';

const DatabaseContext = createContext();

export const useDatabaseContext = () => {
  const context = useContext(DatabaseContext);
  if (!context) {
    throw new Error('useDatabaseContext must be used within a DatabaseProvider');
  }
  return context;
};

export const DatabaseProvider = ({ children }) => {
  const [connectionState, setConnectionState] = useState({
    isConnected: false,
    currentDatabase: null,
    availableDatabases: [],
    connectionConfig: null,
    schema: null,
    loading: false,
    error: null
  });

  // Test database connection
  const testConnection = useCallback(async (config) => {
    setConnectionState(prev => ({ ...prev, loading: true, error: null }));
    
    try {
      const response = await databaseService.testConnection(config);
      
      if (response.success) {
        setConnectionState(prev => ({
          ...prev,
          availableDatabases: response.databases,
          connectionConfig: config,
          loading: false
        }));
        return { success: true, databases: response.databases };
      } else {
        setConnectionState(prev => ({ ...prev, loading: false, error: response.error }));
        return { success: false, error: response.error };
      }
    } catch (error) {
      const errorMessage = error.message || 'Connection test failed';
      setConnectionState(prev => ({ ...prev, loading: false, error: errorMessage }));
      return { success: false, error: errorMessage };
    }
  }, []);

  // Connect to specific database
  const connectToDatabase = useCallback(async (config) => {
    setConnectionState(prev => ({ ...prev, loading: true, error: null }));
    
    try {
      const response = await databaseService.connectToDatabase(config);
      
      if (response.success) {
        setConnectionState(prev => ({
          ...prev,
          isConnected: true,
          currentDatabase: config.database,
          connectionConfig: config,
          loading: false
        }));
        
        // Fetch schema after successful connection
        await fetchSchema();
        
        return { success: true };
      } else {
        setConnectionState(prev => ({ ...prev, loading: false, error: response.error }));
        return { success: false, error: response.error };
      }
    } catch (error) {
      const errorMessage = error.message || 'Database connection failed';
      setConnectionState(prev => ({ ...prev, loading: false, error: errorMessage }));
      return { success: false, error: errorMessage };
    }
  }, []);

  // Fetch database schema
  const fetchSchema = useCallback(async () => {
    if (!connectionState.isConnected) {
      return { success: false, error: 'No database connection' };
    }

    try {
      const response = await databaseService.getSchema();
      
      if (response.success) {
        setConnectionState(prev => ({
          ...prev,
          schema: response.schema
        }));
        return { success: true, schema: response.schema };
      } else {
        setConnectionState(prev => ({ ...prev, error: response.error }));
        return { success: false, error: response.error };
      }
    } catch (error) {
      const errorMessage = error.message || 'Failed to fetch schema';
      setConnectionState(prev => ({ ...prev, error: errorMessage }));
      return { success: false, error: errorMessage };
    }
  }, [connectionState.isConnected]);

  // Get connection status
  const getConnectionStatus = useCallback(async () => {
    try {
      const response = await databaseService.getConnectionStatus();
      
      if (response.success) {
        setConnectionState(prev => ({
          ...prev,
          isConnected: response.status.connected,
          currentDatabase: response.status.database
        }));
        return response.status;
      }
    } catch (error) {
      console.error('Failed to get connection status:', error);
    }
    return null;
  }, []);

  // Disconnect from database
  const disconnect = useCallback(async () => {
    try {
      const response = await databaseService.disconnect();
      
      setConnectionState({
        isConnected: false,
        currentDatabase: null,
        availableDatabases: [],
        connectionConfig: null,
        schema: null,
        loading: false,
        error: null
      });
      
      return response;
    } catch (error) {
      console.error('Failed to disconnect:', error);
      return { success: false, error: error.message };
    }
  }, []);

  // Clear error
  const clearError = useCallback(() => {
    setConnectionState(prev => ({ ...prev, error: null }));
  }, []);

  const value = {
    // State
    ...connectionState,
    
    // Actions
    testConnection,
    connectToDatabase,
    fetchSchema,
    getConnectionStatus,
    disconnect,
    clearError
  };

  return (
    <DatabaseContext.Provider value={value}>
      {children}
    </DatabaseContext.Provider>
  );
};
