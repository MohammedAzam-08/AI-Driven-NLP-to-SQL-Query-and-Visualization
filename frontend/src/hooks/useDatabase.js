/**
 * Custom hook for database operations
 */
import { useDatabaseContext } from '../context/DatabaseContext';

export const useDatabase = () => {
  const context = useDatabaseContext();
  
  return {
    // Connection state
    isConnected: context.isConnected,
    currentDatabase: context.currentDatabase,
    availableDatabases: context.availableDatabases,
    schema: context.schema,
    loading: context.loading,
    error: context.error,
    
    // Connection actions
    testConnection: context.testConnection,
    connectToDatabase: context.connectToDatabase,
    disconnect: context.disconnect,
    clearError: context.clearError,
    
    // Schema actions
    fetchSchema: context.fetchSchema,
    getConnectionStatus: context.getConnectionStatus,
    
    // Helper functions
    isSchemaLoaded: () => context.schema !== null,
    getTableNames: () => {
      if (!context.schema || !context.schema.tables) return [];
      return Object.keys(context.schema.tables);
    },
    
    getTableColumns: (tableName) => {
      if (!context.schema || !context.schema.tables || !context.schema.tables[tableName]) {
        return [];
      }
      return context.schema.tables[tableName].columns || [];
    },
    
    getTableInfo: (tableName) => {
      if (!context.schema || !context.schema.tables) return null;
      return context.schema.tables[tableName] || null;
    }
  };
};
