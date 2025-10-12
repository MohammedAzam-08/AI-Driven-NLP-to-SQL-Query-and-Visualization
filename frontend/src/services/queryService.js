/**
 * Query Service
 * Handles NLP to SQL conversion and query operations
 */
import apiService from './api';

class QueryService {
  // Convert natural language to SQL
  async convertNlpToSql(naturalLanguage) {
    try {
      return await apiService.post('/query/nlp-to-sql', { query: naturalLanguage });
    } catch (error) {
      throw new Error(`NLP to SQL conversion failed: ${error.message}`);
    }
  }

  // Execute natural language query (convert + execute)
  async executeNlpQuery(naturalLanguage) {
    try {
      return await apiService.post('/query/execute-nlp', { query: naturalLanguage });
    } catch (error) {
      throw new Error(`NLP query execution failed: ${error.message}`);
    }
  }

  // Validate SQL query
  async validateSql(sqlQuery) {
    try {
      return await apiService.post('/query/validate-sql', { query: sqlQuery });
    } catch (error) {
      throw new Error(`SQL validation failed: ${error.message}`);
    }
  }

  // Get query suggestions
  async getQuerySuggestions() {
    try {
      return await apiService.post('/query/suggestions');
    } catch (error) {
      throw new Error(`Failed to get suggestions: ${error.message}`);
    }
  }
}

export default new QueryService();
