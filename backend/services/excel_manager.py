import os
import pandas as pd
import json
from typing import Dict, List, Any
from pathlib import Path
import openpyxl
from datetime import datetime

class ExcelManager:
    def __init__(self, knowledge_base_path: str):
        self.knowledge_base_path = Path(knowledge_base_path)
        self.metadata_file = self.knowledge_base_path / "metadata.json"
        self.metadata = self._load_metadata()
    
    def _load_metadata(self) -> Dict[str, Any]:
        """Load existing metadata from JSON file"""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return {}
        return {}
    
    def _save_metadata(self):
        """Save metadata to JSON file"""
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, indent=2, ensure_ascii=False)
    
    def scan_knowledge_base(self) -> Dict[str, Any]:
        """Scan the knowledge base directory for Excel files and extract metadata"""
        excel_extensions = ['.xlsx', '.xls', '.csv']
        files_found = []
        
        for file_path in self.knowledge_base_path.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in excel_extensions:
                try:
                    metadata = self._extract_file_metadata(file_path)
                    files_found.append(metadata)
                except Exception as e:
                    print(f"Error processing {file_path}: {e}")
                    continue
        
        # Update metadata cache
        self.metadata = {
            'files': {file['id']: file for file in files_found},
            'last_scan': datetime.now().isoformat(),
            'total_files': len(files_found)
        }
        
        self._save_metadata()
        return self.metadata
    
    def _extract_file_metadata(self, file_path: Path) -> Dict[str, Any]:
        """Extract metadata from a single Excel file"""
        file_id = str(file_path.relative_to(self.knowledge_base_path))
        
        # Get file stats
        stat = file_path.stat()
        
        # Read Excel file to extract schema
        try:
            if file_path.suffix.lower() == '.csv':
                # For CSV files, read first few rows to get column info
                df = pd.read_csv(file_path, nrows=5)
                sheets = {'Sheet1': self._get_dataframe_schema(df)}
            else:
                # For Excel files, get all sheets
                workbook = openpyxl.load_workbook(file_path, read_only=True)
                sheets = {}
                for sheet_name in workbook.sheetnames:
                    try:
                        df = pd.read_excel(file_path, sheet_name=sheet_name, nrows=5)
                        sheets[sheet_name] = self._get_dataframe_schema(df)
                    except Exception as e:
                        sheets[sheet_name] = {'error': str(e), 'columns': []}
                workbook.close()
        except Exception as e:
            sheets = {'error': str(e), 'columns': []}
        
        return {
            'id': file_id,
            'name': file_path.name,
            'path': str(file_path),
            'size': stat.st_size,
            'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
            'sheets': sheets,
            'file_type': file_path.suffix.lower()
        }
    
    def _get_dataframe_schema(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract schema information from a DataFrame"""
        columns = []
        for col in df.columns:
            col_info = {
                'name': str(col),
                'dtype': str(df[col].dtype),
                'sample_values': df[col].dropna().head(3).tolist(),
                'null_count': df[col].isnull().sum(),
                'unique_count': df[col].nunique()
            }
            columns.append(col_info)
        
        return {
            'columns': columns,
            'row_count': len(df),
            'column_count': len(df.columns)
        }
    
    def get_file_metadata(self, file_id: str) -> Dict[str, Any]:
        """Get metadata for a specific file"""
        return self.metadata.get('files', {}).get(file_id, {})
    
    def get_all_files(self) -> List[Dict[str, Any]]:
        """Get list of all files in knowledge base"""
        return list(self.metadata.get('files', {}).values())
    
    def search_files(self, query: str) -> List[Dict[str, Any]]:
        """Search files based on column names, file names, or content"""
        query_lower = query.lower()
        matching_files = []
        
        for file_id, file_metadata in self.metadata.get('files', {}).items():
            # Search in file name
            if query_lower in file_metadata.get('name', '').lower():
                matching_files.append(file_metadata)
                continue
            
            # Search in column names
            for sheet_name, sheet_data in file_metadata.get('sheets', {}).items():
                if isinstance(sheet_data, dict) and 'columns' in sheet_data:
                    for col in sheet_data['columns']:
                        if query_lower in col.get('name', '').lower():
                            matching_files.append(file_metadata)
                            break
                    if matching_files and file_metadata in matching_files:
                        break
        
        return matching_files
    
    def get_file_path(self, file_id: str) -> str:
        """Get full path to a file by its ID"""
        file_metadata = self.get_file_metadata(file_id)
        return file_metadata.get('path', '')
    
    def refresh_metadata(self):
        """Force refresh of metadata by rescanning files"""
        return self.scan_knowledge_base()

