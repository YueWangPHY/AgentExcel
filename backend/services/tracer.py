import re
import ast
from typing import Dict, List, Any, Set, Optional
import pandas as pd

class ColumnTracer:
    def __init__(self):
        self.column_lineage = {}
        self.file_dependencies = set()
        self.operation_history = []
    
    def trace_code_execution(self, code: str, selected_files: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Trace column usage and data lineage through code execution"""
        
        # Parse the code to extract column references
        column_references = self._extract_column_references(code)
        
        # Map columns to source files
        column_mapping = self._map_columns_to_files(column_references, selected_files)
        
        # Track data transformations
        transformations = self._identify_transformations(code)
        
        # Build lineage graph
        lineage_graph = self._build_lineage_graph(column_mapping, transformations)
        
        return {
            'column_references': column_references,
            'column_mapping': column_mapping,
            'transformations': transformations,
            'lineage_graph': lineage_graph,
            'file_dependencies': list(self.file_dependencies),
            'operation_history': self.operation_history
        }
    
    def _extract_column_references(self, code: str) -> List[Dict[str, Any]]:
        """Extract column references from code"""
        column_refs = []
        
        # Pattern to match DataFrame column access
        patterns = [
            r'df_\d+\[[\'"]([^\'"]+)[\'"]\]',  # df_0['column_name']
            r'df_\d+\.([a-zA-Z_][a-zA-Z0-9_]*)',  # df_0.column_name
            r'\.([a-zA-Z_][a-zA-Z0-9_]*)\[',  # .column_name[
            r'groupby\([\'"]([^\'"]+)[\'"]\)',  # groupby('column_name')
            r'sort_values\([\'"]([^\'"]+)[\'"]\)',  # sort_values('column_name')
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, code)
            for match in matches:
                column_refs.append({
                    'column_name': match,
                    'pattern': pattern,
                    'context': self._get_column_context(code, match)
                })
        
        return column_refs
    
    def _get_column_context(self, code: str, column_name: str) -> str:
        """Get the context around a column reference"""
        lines = code.split('\n')
        for i, line in enumerate(lines):
            if column_name in line:
                start = max(0, i - 2)
                end = min(len(lines), i + 3)
                return '\n'.join(lines[start:end])
        return ""
    
    def _map_columns_to_files(self, column_refs: List[Dict[str, Any]], 
                             selected_files: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Map column references to their source files"""
        mapping = {}
        
        for ref in column_refs:
            column_name = ref['column_name']
            
            # Find which file contains this column
            for file_info in selected_files:
                file_id = file_info.get('file_id', '')
                sheet_name = file_info.get('sheet_name', 'Sheet1')
                
                # This would need to be enhanced with actual file schema lookup
                # For now, we'll create a basic mapping
                mapping[column_name] = {
                    'file_id': file_id,
                    'sheet_name': sheet_name,
                    'file_path': file_id,
                    'column_type': 'unknown',  # Would be determined from actual schema
                    'usage_context': ref['context']
                }
        
        return mapping
    
    def _identify_transformations(self, code: str) -> List[Dict[str, Any]]:
        """Identify data transformations in the code"""
        transformations = []
        
        # Common transformation patterns
        transform_patterns = {
            'filter': r'\.filter\(|\.query\(',
            'groupby': r'\.groupby\(',
            'aggregate': r'\.agg\(|\.sum\(|\.mean\(|\.count\(',
            'sort': r'\.sort_values\(',
            'merge': r'\.merge\(|\.join\(',
            'pivot': r'\.pivot\(',
            'drop': r'\.drop\(',
            'rename': r'\.rename\(',
            'fillna': r'\.fillna\(',
            'astype': r'\.astype\('
        }
        
        for transform_type, pattern in transform_patterns.items():
            if re.search(pattern, code):
                transformations.append({
                    'type': transform_type,
                    'pattern': pattern,
                    'description': self._get_transformation_description(transform_type)
                })
        
        return transformations
    
    def _get_transformation_description(self, transform_type: str) -> str:
        """Get human-readable description of transformation"""
        descriptions = {
            'filter': 'Data filtering operation',
            'groupby': 'Data grouping operation',
            'aggregate': 'Data aggregation operation',
            'sort': 'Data sorting operation',
            'merge': 'Data merging operation',
            'pivot': 'Data pivoting operation',
            'drop': 'Column/row dropping operation',
            'rename': 'Column renaming operation',
            'fillna': 'Missing value filling operation',
            'astype': 'Data type conversion operation'
        }
        return descriptions.get(transform_type, 'Unknown transformation')
    
    def _build_lineage_graph(self, column_mapping: Dict[str, Any], 
                           transformations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Build a lineage graph showing data flow"""
        
        graph = {
            'nodes': [],
            'edges': [],
            'metadata': {}
        }
        
        # Add source nodes (files)
        for column_name, mapping in column_mapping.items():
            file_id = mapping['file_id']
            sheet_name = mapping['sheet_name']
            
            node_id = f"source_{file_id}_{sheet_name}"
            if node_id not in [node['id'] for node in graph['nodes']]:
                graph['nodes'].append({
                    'id': node_id,
                    'type': 'source',
                    'label': f"File: {file_id}",
                    'metadata': {
                        'file_id': file_id,
                        'sheet_name': sheet_name,
                        'columns': [column_name]
                    }
                })
        
        # Add transformation nodes
        for i, transform in enumerate(transformations):
            node_id = f"transform_{i}"
            graph['nodes'].append({
                'id': node_id,
                'type': 'transformation',
                'label': transform['description'],
                'metadata': {
                    'transform_type': transform['type'],
                    'description': transform['description']
                }
            })
        
        # Add edges (simplified - would need more sophisticated analysis)
        for column_name, mapping in column_mapping.items():
            source_id = f"source_{mapping['file_id']}_{mapping['sheet_name']}"
            for i, transform in enumerate(transformations):
                transform_id = f"transform_{i}"
                graph['edges'].append({
                    'from': source_id,
                    'to': transform_id,
                    'label': f"uses {column_name}"
                })
        
        return graph
    
    def generate_lineage_report(self, trace_result: Dict[str, Any]) -> str:
        """Generate a human-readable lineage report"""
        
        report = []
        report.append("=== Data Lineage Report ===\n")
        
        # File dependencies
        report.append("Source Files:")
        for file_id in trace_result.get('file_dependencies', []):
            report.append(f"  - {file_id}")
        
        # Column usage
        report.append("\nColumn Usage:")
        for column_name, mapping in trace_result.get('column_mapping', {}).items():
            report.append(f"  - {column_name} (from {mapping['file_id']})")
        
        # Transformations
        report.append("\nData Transformations:")
        for transform in trace_result.get('transformations', []):
            report.append(f"  - {transform['description']}")
        
        # Lineage graph summary
        graph = trace_result.get('lineage_graph', {})
        report.append(f"\nLineage Graph:")
        report.append(f"  - {len(graph.get('nodes', []))} nodes")
        report.append(f"  - {len(graph.get('edges', []))} connections")
        
        return '\n'.join(report)
    
    def get_column_provenance(self, column_name: str, trace_result: Dict[str, Any]) -> Dict[str, Any]:
        """Get provenance information for a specific column"""
        
        column_mapping = trace_result.get('column_mapping', {})
        if column_name not in column_mapping:
            return {'error': 'Column not found in trace'}
        
        mapping = column_mapping[column_name]
        
        return {
            'column_name': column_name,
            'source_file': mapping['file_id'],
            'source_sheet': mapping['sheet_name'],
            'column_type': mapping.get('column_type', 'unknown'),
            'usage_context': mapping.get('usage_context', ''),
            'transformations': self._get_column_transformations(column_name, trace_result)
        }
    
    def _get_column_transformations(self, column_name: str, trace_result: Dict[str, Any]) -> List[str]:
        """Get transformations applied to a specific column"""
        transformations = []
        
        # This would need more sophisticated analysis of the actual code
        # For now, return a simplified version
        for transform in trace_result.get('transformations', []):
            if column_name in transform.get('description', ''):
                transformations.append(transform['description'])
        
        return transformations
    
    def export_lineage_json(self, trace_result: Dict[str, Any]) -> str:
        """Export lineage information as JSON"""
        import json
        return json.dumps(trace_result, indent=2, default=str)
    
    def export_lineage_csv(self, trace_result: Dict[str, Any]) -> str:
        """Export lineage information as CSV"""
        import csv
        import io
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Column', 'Source_File', 'Source_Sheet', 'Transformations'])
        
        # Write data
        for column_name, mapping in trace_result.get('column_mapping', {}).items():
            transformations = ', '.join(self._get_column_transformations(column_name, trace_result))
            writer.writerow([
                column_name,
                mapping['file_id'],
                mapping['sheet_name'],
                transformations
            ])
        
        return output.getvalue()

