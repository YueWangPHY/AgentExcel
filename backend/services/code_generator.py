import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import re
import os

class CodeGenerator:
    def __init__(self, knowledge_base_path: str):
        self.knowledge_base_path = knowledge_base_path
    
    def generate_analysis_code(self, query: str, selected_files: List[Dict[str, Any]], 
                             file_schemas: Dict[str, Any], nlp_processor) -> str:
        """Generate Python pandas code for data analysis"""
        
        # Use NLP processor to generate code
        code = nlp_processor.generate_analysis_code(query, selected_files, file_schemas)
        
        # Post-process the code to add safety measures and traceability
        processed_code = self._post_process_code(code, selected_files)
        
        return processed_code
    
    def _post_process_code(self, code: str, selected_files: List[Dict[str, Any]]) -> str:
        """Post-process generated code to add safety and traceability"""
        
        # Add imports and setup
        setup_code = """
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# Set display options for better output
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)

print("=== Excel AI Agent Analysis ===")
print("Starting data analysis...")
"""
        
        # Add file loading with error handling
        file_loading_code = self._generate_file_loading_code(selected_files)
        
        # Add traceability comments
        traceability_code = self._add_traceability_comments(code, selected_files)
        
        # Add result handling
        result_handling_code = """
# Store results for traceability
analysis_results = {
    'dataframes': {},
    'summary_stats': {},
    'visualizations': []
}

# Capture any created dataframes
for var_name in locals():
    if isinstance(locals()[var_name], pd.DataFrame):
        analysis_results['dataframes'][var_name] = locals()[var_name]

print("\\n=== Analysis Complete ===")
"""
        
        # Combine all parts
        final_code = setup_code + file_loading_code + traceability_code + result_handling_code
        
        return final_code
    
    def _generate_file_loading_code(self, selected_files: List[Dict[str, Any]]) -> str:
        """Generate code to load selected files safely"""
        loading_code = "\n# Load data files with error handling\n"
        
        for i, file_info in enumerate(selected_files):
            file_id = file_info.get('file_id', '')
            sheet_name = file_info.get('sheet_name', 'Sheet1')
            file_path = os.path.join(self.knowledge_base_path, file_id)
            
            loading_code += f"""
try:
    # Load file: {file_id}
    df_{i} = pd.read_excel('{file_path}', sheet_name='{sheet_name}')
    print(f"Loaded {{len(df_{i})}} rows from {file_id}")
    print(f"Columns: {{list(df_{i}.columns)}}")
except Exception as e:
    print(f"Error loading {file_id}: {{e}}")
    df_{i} = pd.DataFrame()
"""
        
        return loading_code
    
    def _add_traceability_comments(self, code: str, selected_files: List[Dict[str, Any]]) -> str:
        """Add traceability comments to the generated code"""
        
        # Find data operations in the code
        operations = self._identify_data_operations(code)
        
        traceability = "\n# Data Lineage and Traceability\n"
        traceability += "# This analysis uses the following data sources:\n"
        
        for file_info in selected_files:
            traceability += f"# - {file_info.get('file_id', '')} (Sheet: {file_info.get('sheet_name', '')})\n"
        
        traceability += f"# Analysis operations: {', '.join(operations)}\n"
        traceability += "\n# Generated analysis code:\n"
        
        return traceability + code
    
    def _identify_data_operations(self, code: str) -> List[str]:
        """Identify data operations in the code"""
        operations = []
        
        # Common pandas operations
        operation_patterns = {
            'groupby': r'\.groupby\(',
            'filter': r'\.filter\(',
            'sort': r'\.sort_values\(',
            'aggregate': r'\.agg\(',
            'merge': r'\.merge\(',
            'pivot': r'\.pivot\(',
            'describe': r'\.describe\(',
            'correlation': r'\.corr\(',
            'plot': r'\.plot\('
        }
        
        for operation, pattern in operation_patterns.items():
            if re.search(pattern, code):
                operations.append(operation)
        
        return operations
    
    def generate_visualization_code(self, data_summary: Dict[str, Any]) -> str:
        """Generate code for data visualization"""
        viz_code = """
# Generate visualizations
plt.style.use('default')
fig, axes = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle('Data Analysis Results', fontsize=16)

# Plot 1: Data distribution
if 'df_0' in locals() and not df_0.empty:
    df_0.hist(ax=axes[0,0], bins=20)
    axes[0,0].set_title('Data Distribution')

# Plot 2: Correlation heatmap
if 'df_0' in locals() and not df_0.empty:
    numeric_cols = df_0.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 1:
        corr_matrix = df_0[numeric_cols].corr()
        sns.heatmap(corr_matrix, annot=True, ax=axes[0,1], cmap='coolwarm')
        axes[0,1].set_title('Correlation Matrix')

# Plot 3: Summary statistics
if 'df_0' in locals() and not df_0.empty:
    summary_stats = df_0.describe()
    summary_stats.plot(kind='bar', ax=axes[1,0])
    axes[1,0].set_title('Summary Statistics')

# Plot 4: Missing data
if 'df_0' in locals() and not df_0.empty:
    missing_data = df_0.isnull().sum()
    missing_data.plot(kind='bar', ax=axes[1,1])
    axes[1,1].set_title('Missing Data by Column')

plt.tight_layout()
plt.show()

print("Visualizations generated successfully!")
"""
        return viz_code
    
    def validate_code(self, code: str) -> Dict[str, Any]:
        """Validate generated code for safety and correctness"""
        validation_result = {
            'is_safe': True,
            'warnings': [],
            'errors': [],
            'suggestions': []
        }
        
        # Check for dangerous operations
        dangerous_patterns = [
            r'os\.system\(',
            r'subprocess\.',
            r'exec\(',
            r'eval\(',
            r'__import__\(',
            r'open\(',
            r'file\('
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, code):
                validation_result['is_safe'] = False
                validation_result['errors'].append(f"Potentially dangerous operation found: {pattern}")
        
        # Check for required imports
        required_imports = ['pandas', 'numpy']
        for import_name in required_imports:
            if f'import {import_name}' not in code and f'from {import_name}' not in code:
                validation_result['warnings'].append(f"Missing import: {import_name}")
        
        # Check for error handling
        if 'try:' not in code and 'except' not in code:
            validation_result['suggestions'].append("Consider adding error handling for file operations")
        
        return validation_result

