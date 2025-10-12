"""
Google Gemini AI Client
Handles NLP to SQL conversion using Google's Gemini AI
"""
import google.generativeai as genai
import logging
import re
from typing import Dict, Any, Optional, Tuple
from ..config import Config

logger = logging.getLogger(__name__)

class GeminiClient:
    """Client for Google Gemini AI API"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini client
        
        Args:
            api_key: Google Gemini API key. If None, will use config.
        """
        self.api_key = api_key or Config.GEMINI_API_KEY
        self.model = None
        
        if self.api_key:
            self.configure_api()
    
    def configure_api(self, api_key: Optional[str] = None):
        """
        Configure Gemini API
        
        Args:
            api_key: API key to use. If None, uses instance api_key.
        """
        try:
            if api_key:
                self.api_key = api_key
            
            if not self.api_key:
                raise ValueError("API key is required")
            
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            logger.info("Gemini API configured successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to configure Gemini API: {str(e)}")
            self.model = None
            return False
    
    def is_configured(self) -> bool:
        """Check if API is properly configured"""
        return self.model is not None
    
    def generate_sql_query(self, natural_language: str, schema_info: Dict[str, Any]) -> Tuple[bool, Any]:
        """
        Convert natural language to SQL query
        
        Args:
            natural_language: User's natural language query
            schema_info: Database schema information
            
        Returns:
            Tuple of (success: bool, result: dict or error message)
        """
        if not self.is_configured():
            return False, "Gemini API not configured. Please set your API key."
        
        try:
            # Create schema context for the AI
            schema_context = self._create_schema_context(schema_info)
            
            # Create the prompt
            prompt = self._create_sql_prompt(natural_language, schema_context)
            
            # Generate response
            response = self.model.generate_content(prompt)
            
            if not response or not response.text:
                return False, "No response generated from Gemini AI"
            
            # Extract SQL query from response
            sql_query = self._extract_sql_from_response(response.text)
            
            if not sql_query:
                return False, "Could not extract valid SQL query from AI response"
            
            result = {
                'sql_query': sql_query,
                'explanation': self._extract_explanation_from_response(response.text),
                'confidence': self._assess_query_confidence(sql_query, schema_info)
            }
            
            logger.info(f"Successfully generated SQL query: {sql_query}")
            return True, result
            
        except Exception as e:
            logger.error(f"Failed to generate SQL query: {str(e)}")
            return False, str(e)
    
    def _create_schema_context(self, schema_info: Dict[str, Any]) -> str:
        """Create schema context for AI prompt"""
        context_parts = []
        
        context_parts.append(f"Database: {schema_info.get('database_name', 'Unknown')}")
        context_parts.append("\\nTables and their structures:")
        
        for table_name, table_info in schema_info.get('tables', {}).items():
            context_parts.append(f"\\nTable: {table_name}")
            
            # Add columns
            columns = []
            for column in table_info.get('columns', []):
                column_desc = f"{column['name']} ({column['type']}"
                if not column['nullable']:
                    column_desc += ", NOT NULL"
                if column.get('default'):
                    column_desc += f", DEFAULT {column['default']}"
                column_desc += ")"
                columns.append(column_desc)
            
            if columns:
                context_parts.append(f"  Columns: {', '.join(columns)}")
            
            # Add primary keys
            if table_info.get('primary_keys'):
                context_parts.append(f"  Primary Key: {', '.join(table_info['primary_keys'])}")
            
            # Add foreign keys
            for fk in table_info.get('foreign_keys', []):
                fk_desc = f"{', '.join(fk['columns'])} -> {fk['referred_table']}.{', '.join(fk['referred_columns'])}"
                context_parts.append(f"  Foreign Key: {fk_desc}")
        
        return '\\n'.join(context_parts)
    
    def _create_sql_prompt(self, natural_language: str, schema_context: str) -> str:
        """Create the prompt for SQL generation"""
        prompt = f"""You are an expert SQL query generator. Based on the provided database schema, convert the natural language question into a precise SQL query.

Database Schema:
{schema_context}

Natural Language Question: "{natural_language}"

Instructions:
1. Generate a SQL query that accurately answers the question
2. Use proper SQL syntax and formatting
3. Only use tables and columns that exist in the provided schema
4. Include appropriate JOINs when querying multiple tables
5. Use proper WHERE clauses for filtering
6. Include ORDER BY, GROUP BY, or other clauses as needed
7. Provide a brief explanation of what the query does

Format your response as:
SQL Query:
```sql
[Your SQL query here]
```

Explanation:
[Brief explanation of what the query does and how it answers the question]
"""
        return prompt
    
    def _extract_sql_from_response(self, response_text: str) -> Optional[str]:
        """Extract SQL query from AI response"""
        # Look for SQL code blocks
        sql_pattern = r'```sql\\s*([\\s\\S]*?)```'
        match = re.search(sql_pattern, response_text, re.IGNORECASE)
        
        if match:
            sql_query = match.group(1).strip()
            return sql_query
        
        # Look for SELECT statements directly
        select_pattern = r'(SELECT[\\s\\S]*?;?)'
        match = re.search(select_pattern, response_text, re.IGNORECASE)
        
        if match:
            return match.group(1).strip().rstrip(';')
        
        return None
    
    def _extract_explanation_from_response(self, response_text: str) -> str:
        """Extract explanation from AI response"""
        explanation_pattern = r'Explanation:\\s*([\\s\\S]*?)(?:\\n\\n|$)'
        match = re.search(explanation_pattern, response_text, re.IGNORECASE)
        
        if match:
            return match.group(1).strip()
        
        return "No explanation provided"
    
    def _assess_query_confidence(self, sql_query: str, schema_info: Dict[str, Any]) -> str:
        """Assess confidence level of generated query"""
        # Simple confidence assessment based on query structure
        confidence_score = 0
        
        # Check if query uses existing tables
        tables = schema_info.get('tables', {}).keys()
        for table in tables:
            if table.lower() in sql_query.lower():
                confidence_score += 1
        
        # Check for basic SQL structure
        if 'SELECT' in sql_query.upper():
            confidence_score += 1
        if 'FROM' in sql_query.upper():
            confidence_score += 1
        
        # Determine confidence level
        if confidence_score >= 3:
            return "High"
        elif confidence_score >= 2:
            return "Medium"
        else:
            return "Low"
    
    def test_api_connection(self) -> Tuple[bool, str]:
        """
        Test API connection with a simple request
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        if not self.is_configured():
            return False, "API not configured"
        
        try:
            test_prompt = "Generate a simple SQL query to select all records from a table called 'test'."
            response = self.model.generate_content(test_prompt)
            
            if response and response.text:
                return True, "API connection successful"
            else:
                return False, "No response from API"
                
        except Exception as e:
            return False, f"API test failed: {str(e)}"
