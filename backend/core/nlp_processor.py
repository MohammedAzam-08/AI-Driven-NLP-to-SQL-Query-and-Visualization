"""
NLP Processing Module
Handles natural language processing and query optimization
"""
import re
import logging
from typing import Dict, List, Tuple, Optional

logger = logging.getLogger(__name__)

class NLPProcessor:
    """Natural Language Processing utilities for SQL query generation"""
    
    def __init__(self):
        self.intent_patterns = {
            'select': [
                r'\b(show|display|get|find|list|select)\b',
                r'\b(what|which|how many)\b',
                r'\b(all|every)\b'
            ],
            'count': [
                r'\b(how many|count|number of)\b',
                r'\b(total|sum)\b'
            ],
            'filter': [
                r'\b(where|with|having)\b',
                r'\b(equals?|is|are)\b',
                r'\b(greater|less|more|fewer)\b',
                r'\b(like|contains|includes)\b'
            ],
            'sort': [
                r'\b(order|sort|arrange)\b',
                r'\b(ascending|descending|asc|desc)\b',
                r'\b(highest|lowest|first|last)\b'
            ],
            'group': [
                r'\b(group by|grouped|categorize)\b',
                r'\b(per|each|every)\b'
            ],
            'join': [
                r'\b(with|and|along with|together)\b',
                r'\b(related|associated|connected)\b',
                r'\b(from both|combine)\b'
            ]
        }
    
    def analyze_intent(self, natural_query: str) -> Dict[str, float]:
        """
        Analyze the intent of a natural language query
        
        Args:
            natural_query: The natural language query
            
        Returns:
            Dict with intent scores
        """
        query_lower = natural_query.lower()
        intents = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                matches = len(re.findall(pattern, query_lower))
                score += matches
            
            # Normalize score
            intents[intent] = min(score / len(patterns), 1.0)
        
        return intents
    
    def extract_entities(self, natural_query: str, schema_info: Dict) -> Dict[str, List[str]]:
        """
        Extract database entities (tables, columns) mentioned in the query
        
        Args:
            natural_query: The natural language query
            schema_info: Database schema information
            
        Returns:
            Dict containing extracted entities
        """
        query_lower = natural_query.lower()
        entities = {
            'tables': [],
            'columns': [],
            'values': []
        }
        
        # Extract table names
        for table_name in schema_info.get('tables', {}).keys():
            table_variants = [
                table_name.lower(),
                table_name.lower().replace('_', ' '),
                table_name.lower().rstrip('s'),  # Remove plural 's'
            ]
            
            for variant in table_variants:
                if variant in query_lower:
                    if table_name not in entities['tables']:
                        entities['tables'].append(table_name)
                    break
        
        # Extract column names
        for table_name, table_info in schema_info.get('tables', {}).items():
            for column in table_info.get('columns', []):
                column_name = column['name'].lower()
                column_variants = [
                    column_name,
                    column_name.replace('_', ' '),
                    column_name.replace('id', ' id'),
                ]
                
                for variant in column_variants:
                    if variant in query_lower:
                        if column['name'] not in entities['columns']:
                            entities['columns'].append(column['name'])
                        break
        
        # Extract potential values (quoted strings, numbers)
        value_patterns = [
            r"'([^']+)'",  # Single quoted strings
            r'"([^"]+)"',  # Double quoted strings
            r'\b(\d+)\b',  # Numbers
        ]
        
        for pattern in value_patterns:
            matches = re.findall(pattern, natural_query)
            entities['values'].extend(matches)
        
        return entities
    
    def suggest_table_relationships(self, mentioned_tables: List[str], schema_info: Dict) -> List[Dict]:
        """
        Suggest relationships between mentioned tables
        
        Args:
            mentioned_tables: List of table names mentioned in query
            schema_info: Database schema information
            
        Returns:
            List of suggested relationships
        """
        relationships = []
        
        if len(mentioned_tables) < 2:
            return relationships
        
        # Look for foreign key relationships
        for table_name in mentioned_tables:
            table_info = schema_info.get('tables', {}).get(table_name, {})
            foreign_keys = table_info.get('foreign_keys', [])
            
            for fk in foreign_keys:
                if fk['referred_table'] in mentioned_tables:
                    relationships.append({
                        'type': 'foreign_key',
                        'from_table': table_name,
                        'from_columns': fk['columns'],
                        'to_table': fk['referred_table'],
                        'to_columns': fk['referred_columns']
                    })
        
        # Look for common column names (potential relationships)
        if not relationships:
            for i, table1 in enumerate(mentioned_tables):
                for table2 in mentioned_tables[i+1:]:
                    table1_info = schema_info.get('tables', {}).get(table1, {})
                    table2_info = schema_info.get('tables', {}).get(table2, {})
                    
                    table1_columns = [col['name'].lower() for col in table1_info.get('columns', [])]
                    table2_columns = [col['name'].lower() for col in table2_info.get('columns', [])]
                    
                    common_columns = list(set(table1_columns) & set(table2_columns))
                    
                    # Look for ID patterns
                    for col in common_columns:
                        if 'id' in col or col.endswith('_id'):
                            relationships.append({
                                'type': 'inferred',
                                'from_table': table1,
                                'from_columns': [col],
                                'to_table': table2,
                                'to_columns': [col],
                                'confidence': 0.7
                            })
        
        return relationships
    
    def preprocess_query(self, natural_query: str) -> str:
        """
        Preprocess natural language query for better AI understanding
        
        Args:
            natural_query: Raw natural language query
            
        Returns:
            Preprocessed query
        """
        # Remove extra whitespace
        query = ' '.join(natural_query.split())
        
        # Normalize common phrases
        normalizations = {
            r'\bhow many\b': 'count',
            r'\bshow me\b': 'show',
            r'\bgive me\b': 'show',
            r'\bget me\b': 'show',
            r'\bfind me\b': 'find',
            r'\ball of\b': 'all',
            r'\bevery\b': 'all',
        }
        
        for pattern, replacement in normalizations.items():
            query = re.sub(pattern, replacement, query, flags=re.IGNORECASE)
        
        return query.strip()
    
    def validate_query_complexity(self, natural_query: str, schema_info: Dict) -> Dict[str, any]:
        """
        Assess query complexity and provide recommendations
        
        Args:
            natural_query: Natural language query
            schema_info: Database schema information
            
        Returns:
            Dict with complexity assessment
        """
        intents = self.analyze_intent(natural_query)
        entities = self.extract_entities(natural_query, schema_info)
        
        complexity_score = 0
        complexity_factors = []
        
        # Multiple tables increase complexity
        if len(entities['tables']) > 1:
            complexity_score += 2
            complexity_factors.append(f"Multiple tables: {', '.join(entities['tables'])}")
        
        # Multiple intents increase complexity
        active_intents = [intent for intent, score in intents.items() if score > 0.5]
        if len(active_intents) > 2:
            complexity_score += 1
            complexity_factors.append(f"Multiple operations: {', '.join(active_intents)}")
        
        # Aggregations increase complexity
        if intents.get('count', 0) > 0.5 or intents.get('group', 0) > 0.5:
            complexity_score += 1
            complexity_factors.append("Aggregation operations")
        
        # Determine complexity level
        if complexity_score <= 1:
            complexity_level = "Low"
        elif complexity_score <= 3:
            complexity_level = "Medium"
        else:
            complexity_level = "High"
        
        return {
            'complexity_level': complexity_level,
            'complexity_score': complexity_score,
            'factors': complexity_factors,
            'recommendations': self._get_complexity_recommendations(complexity_level)
        }
    
    def _get_complexity_recommendations(self, complexity_level: str) -> List[str]:
        """Get recommendations based on complexity level"""
        recommendations = {
            "Low": [
                "This query should be straightforward to convert to SQL",
                "Consider being more specific about columns if needed"
            ],
            "Medium": [
                "This query involves multiple operations - verify the results",
                "Consider breaking down into simpler queries if needed",
                "Check for proper table relationships"
            ],
            "High": [
                "This is a complex query - review the generated SQL carefully",
                "Consider simplifying the request or breaking it into parts",
                "Verify that all table relationships are correct",
                "Test with a small dataset first"
            ]
        }
        
        return recommendations.get(complexity_level, [])
