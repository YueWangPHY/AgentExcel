import openai
import json
from typing import Dict, List, Any, Optional
from .indexer import FileIndexer
from ..prompts.analysis_prompts import (
    FILE_SELECTION_PROMPT, 
    CODE_GENERATION_PROMPT, 
    QUERY_UNDERSTANDING_PROMPT,
    COLUMN_MAPPING_PROMPT
)

class NLPProcessor:
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(api_key=api_key)
        self.indexer = None
    
    def set_indexer(self, indexer: FileIndexer):
        """Set the file indexer for this processor"""
        self.indexer = indexer
    
    def understand_query(self, query: str) -> Dict[str, Any]:
        """Extract structured information from natural language query"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert at understanding data analysis queries."},
                    {"role": "user", "content": QUERY_UNDERSTANDING_PROMPT.format(user_query=query)}
                ],
                temperature=0.1
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            print(f"Error understanding query: {e}")
            return {
                "intent": "unknown",
                "entities": [],
                "metrics": [],
                "time_references": [],
                "comparisons": [],
                "filters": [],
                "output_format": "table",
                "complexity": "simple"
            }
    
    def select_files(self, query: str, file_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Select appropriate files based on query and available metadata"""
        if not self.indexer:
            raise ValueError("Indexer not set. Call set_indexer() first.")
        
        # Get file metadata in a readable format
        files_info = []
        for file_id, file_data in file_metadata.get('files', {}).items():
            file_info = {
                'file_id': file_id,
                'name': file_data.get('name', ''),
                'sheets': {}
            }
            
            for sheet_name, sheet_data in file_data.get('sheets', {}).items():
                if isinstance(sheet_data, dict) and 'columns' in sheet_data:
                    file_info['sheets'][sheet_name] = {
                        'columns': [col.get('name', '') for col in sheet_data.get('columns', [])],
                        'row_count': sheet_data.get('row_count', 0)
                    }
            
            files_info.append(file_info)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert data analyst who selects appropriate files for analysis."},
                    {"role": "user", "content": FILE_SELECTION_PROMPT.format(
                        file_metadata=json.dumps(files_info, indent=2),
                        user_query=query
                    )}
                ],
                temperature=0.1
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            print(f"Error selecting files: {e}")
            return {
                "selected_files": [],
                "analysis_intent": {"operation_type": "unknown"},
                "required_columns": [],
                "explanation": "Error in file selection"
            }
    
    def map_columns(self, query: str, available_columns: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Map user query terms to actual database columns"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert at mapping user terms to database columns."},
                    {"role": "user", "content": COLUMN_MAPPING_PROMPT.format(
                        user_query=query,
                        available_columns=json.dumps(available_columns, indent=2)
                    )}
                ],
                temperature=0.1
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            print(f"Error mapping columns: {e}")
            return {
                "mappings": [],
                "unmapped_terms": [],
                "suggestions": []
            }
    
    def generate_analysis_code(self, query: str, selected_files: List[Dict[str, Any]], 
                             file_schemas: Dict[str, Any]) -> str:
        """Generate Python pandas code for the analysis"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a Python data analysis expert. Generate clean, executable pandas code."},
                    {"role": "user", "content": CODE_GENERATION_PROMPT.format(
                        user_query=query,
                        selected_files=json.dumps(selected_files, indent=2),
                        file_schemas=json.dumps(file_schemas, indent=2)
                    )}
                ],
                temperature=0.1
            )
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error generating code: {e}")
            return f"# Error generating code: {e}\nprint('Unable to generate analysis code')"
    
    def explain_results(self, query: str, results: Any, code: str) -> str:
        """Generate explanation of analysis results"""
        try:
            explanation_prompt = f"""
            Explain the results of this data analysis in simple terms.
            
            Original Query: "{query}"
            Generated Code: {code}
            Results: {str(results)[:1000]}...
            
            Provide a clear, concise explanation of what the analysis found and what it means.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert data analyst who explains results clearly."},
                    {"role": "user", "content": explanation_prompt}
                ],
                temperature=0.3
            )
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error explaining results: {e}")
            return "Unable to generate explanation of results."
    
    def suggest_analysis(self, file_metadata: Dict[str, Any]) -> List[str]:
        """Suggest possible analyses based on available data"""
        try:
            # Get a summary of available data
            data_summary = []
            for file_id, file_data in file_metadata.get('files', {}).items():
                for sheet_name, sheet_data in file_data.get('sheets', {}).items():
                    if isinstance(sheet_data, dict) and 'columns' in sheet_data:
                        columns = [col.get('name', '') for col in sheet_data.get('columns', [])]
                        data_summary.append(f"File: {file_data.get('name', '')}, Sheet: {sheet_name}, Columns: {', '.join(columns)}")
            
            suggestion_prompt = f"""
            Based on the available data, suggest 5 interesting analyses that could be performed:
            
            Available Data:
            {chr(10).join(data_summary)}
            
            Suggest practical, actionable analyses that would provide business value.
            Return as a JSON array of analysis suggestions.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a business intelligence expert who suggests valuable data analyses."},
                    {"role": "user", "content": suggestion_prompt}
                ],
                temperature=0.7
            )
            
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"Error suggesting analyses: {e}")
            return [
                "Analyze trends over time",
                "Compare different categories",
                "Calculate summary statistics",
                "Identify outliers and anomalies",
                "Create visualizations"
            ]

