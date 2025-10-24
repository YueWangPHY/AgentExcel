from typing import Dict, List, Any
from .excel_manager import ExcelManager
import json

class FileIndexer:
    def __init__(self, excel_manager: ExcelManager):
        self.excel_manager = excel_manager
        self.index = {}
    
    def build_index(self) -> Dict[str, Any]:
        """Build a searchable index of all files and their schemas"""
        metadata = self.excel_manager.scan_knowledge_base()
        
        index = {
            'files_by_column': {},  # column_name -> [file_ids]
            'files_by_type': {},    # data_type -> [file_ids]
            'files_by_name': {},    # file_name -> file_id
            'column_semantics': {}, # semantic descriptions of columns
            'file_descriptions': {} # AI-generated descriptions of files
        }
        
        for file_id, file_metadata in metadata.get('files', {}).items():
            file_name = file_metadata.get('name', '')
            index['files_by_name'][file_name.lower()] = file_id
            
            # Index by columns
            for sheet_name, sheet_data in file_metadata.get('sheets', {}).items():
                if isinstance(sheet_data, dict) and 'columns' in sheet_data:
                    for col in sheet_data['columns']:
                        col_name = col.get('name', '').lower()
                        col_type = col.get('dtype', '')
                        
                        # Index by column name
                        if col_name not in index['files_by_column']:
                            index['files_by_column'][col_name] = []
                        index['files_by_column'][col_name].append({
                            'file_id': file_id,
                            'sheet': sheet_name,
                            'column': col.get('name', ''),
                            'dtype': col_type
                        })
                        
                        # Index by data type
                        if col_type not in index['files_by_type']:
                            index['files_by_type'][col_type] = []
                        index['files_by_type'][col_type].append({
                            'file_id': file_id,
                            'sheet': sheet_name,
                            'column': col.get('name', ''),
                            'dtype': col_type
                        })
        
        self.index = index
        return index
    
    def find_files_by_columns(self, column_names: List[str]) -> List[Dict[str, Any]]:
        """Find files that contain specific column names"""
        matching_files = []
        
        for col_name in column_names:
            col_lower = col_name.lower()
            if col_lower in self.index.get('files_by_column', {}):
                matching_files.extend(self.index['files_by_column'][col_lower])
        
        return matching_files
    
    def find_files_by_type(self, data_type: str) -> List[Dict[str, Any]]:
        """Find files containing columns of a specific data type"""
        return self.index.get('files_by_type', {}).get(data_type, [])
    
    def find_files_by_name(self, name_pattern: str) -> List[str]:
        """Find files by name pattern"""
        name_lower = name_pattern.lower()
        matching_file_ids = []
        
        for file_name, file_id in self.index.get('files_by_name', {}).items():
            if name_lower in file_name:
                matching_file_ids.append(file_id)
        
        return matching_file_ids
    
    def get_column_semantics(self, file_id: str, sheet_name: str, column_name: str) -> str:
        """Get semantic description of a column"""
        key = f"{file_id}:{sheet_name}:{column_name}"
        return self.index.get('column_semantics', {}).get(key, "")
    
    def set_column_semantics(self, file_id: str, sheet_name: str, column_name: str, description: str):
        """Set semantic description for a column"""
        key = f"{file_id}:{sheet_name}:{column_name}"
        if 'column_semantics' not in self.index:
            self.index['column_semantics'] = {}
        self.index['column_semantics'][key] = description
    
    def get_file_description(self, file_id: str) -> str:
        """Get AI-generated description of a file"""
        return self.index.get('file_descriptions', {}).get(file_id, "")
    
    def set_file_description(self, file_id: str, description: str):
        """Set AI-generated description for a file"""
        if 'file_descriptions' not in self.index:
            self.index['file_descriptions'] = {}
        self.index['file_descriptions'][file_id] = description
    
    def search_semantic(self, query: str) -> List[Dict[str, Any]]:
        """Perform semantic search across file descriptions and column semantics"""
        query_lower = query.lower()
        results = []
        
        # Search in file descriptions
        for file_id, description in self.index.get('file_descriptions', {}).items():
            if query_lower in description.lower():
                file_metadata = self.excel_manager.get_file_metadata(file_id)
                results.append({
                    'file_id': file_id,
                    'match_type': 'file_description',
                    'match_score': self._calculate_match_score(query_lower, description.lower()),
                    'metadata': file_metadata
                })
        
        # Search in column semantics
        for key, description in self.index.get('column_semantics', {}).items():
            if query_lower in description.lower():
                file_id, sheet_name, column_name = key.split(':')
                file_metadata = self.excel_manager.get_file_metadata(file_id)
                results.append({
                    'file_id': file_id,
                    'sheet': sheet_name,
                    'column': column_name,
                    'match_type': 'column_semantics',
                    'match_score': self._calculate_match_score(query_lower, description.lower()),
                    'metadata': file_metadata
                })
        
        # Sort by match score
        results.sort(key=lambda x: x['match_score'], reverse=True)
        return results
    
    def _calculate_match_score(self, query: str, text: str) -> float:
        """Calculate a simple match score between query and text"""
        if query in text:
            return len(query) / len(text)
        return 0.0

