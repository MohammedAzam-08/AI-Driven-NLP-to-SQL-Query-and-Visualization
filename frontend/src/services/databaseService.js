/**
 * Database Service
 * Handles all database-related API calls
 */
import apiService from './api';

class DatabaseService {
  // Test database connection
  async testConnection(connectionData) {
    try {
      return await apiService.post('/database/test-connection', connectionData);
    } catch (error) {
      throw new Error(`Connection test failed: ${error.message}`);
    }
  }

  // Connect to specific database
  async connectToDatabase(connectionData) {
    try {
      return await apiService.post('/database/connect', connectionData);
    } catch (error) {
      throw new Error(`Database connection failed: ${error.message}`);
    }
  }

  // Get database schema
  async getSchema() {
    try {
      return await apiService.get('/database/schema');
    } catch (error) {
      throw new Error(`Failed to get schema: ${error.message}`);
    }
  }

  // Execute SQL query
  async executeQuery(query) {
    try {
      return await apiService.post('/database/execute', { query });
    } catch (error) {
      throw new Error(`Query execution failed: ${error.message}`);
    }
  }

  // Get connection status
  async getConnectionStatus() {
    try {
      return await apiService.get('/database/status');
    } catch (error) {
      throw new Error(`Failed to get connection status: ${error.message}`);
    }
  }

  // Disconnect from database
  async disconnect() {
    try {
      return await apiService.post('/database/disconnect');
    } catch (error) {
      throw new Error(`Disconnection failed: ${error.message}`);
    }
  }
}

export default new DatabaseService();
