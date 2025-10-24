import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import io
import sys
import traceback
from typing import Dict, Any, List, Optional
import json
from datetime import datetime

class CodeExecutor:
    def __init__(self):
        self.execution_results = {}
        self.dataframes = {}
        self.plots = []
        self.error_log = []
    
    def execute_code(self, code: str, task_id: str) -> Dict[str, Any]:
        """Execute Python code safely and capture results"""
        
        # Create a new execution environment
        exec_globals = {
            'pd': pd,
            'np': np,
            'plt': plt,
            'sns': sns,
            '__builtins__': {
                'print': self._capture_print,
                'len': len,
                'str': str,
                'int': int,
                'float': float,
                'list': list,
                'dict': dict,
                'tuple': tuple,
                'set': set,
                'range': range,
                'enumerate': enumerate,
                'zip': zip,
                'min': min,
                'max': max,
                'sum': sum,
                'abs': abs,
                'round': round,
                'sorted': sorted,
                'reversed': reversed,
                'any': any,
                'all': all
            }
        }
        
        exec_locals = {}
        captured_output = io.StringIO()
        
        # Redirect stdout to capture print statements
        old_stdout = sys.stdout
        sys.stdout = captured_output
        
        try:
            # Execute the code
            exec(code, exec_globals, exec_locals)
            
            # Capture any generated plots
            plots = self._capture_plots()
            
            # Extract dataframes and results
            dataframes = self._extract_dataframes(exec_locals)
            summary_stats = self._extract_summary_stats(exec_locals)
            
            # Get captured output
            output = captured_output.getvalue()
            
            result = {
                'task_id': task_id,
                'status': 'success',
                'output': output,
                'dataframes': dataframes,
                'summary_stats': summary_stats,
                'plots': plots,
                'execution_time': datetime.now().isoformat(),
                'error': None
            }
            
        except Exception as e:
            error_msg = str(e)
            traceback_info = traceback.format_exc()
            
            result = {
                'task_id': task_id,
                'status': 'error',
                'output': captured_output.getvalue(),
                'dataframes': {},
                'summary_stats': {},
                'plots': [],
                'execution_time': datetime.now().isoformat(),
                'error': {
                    'message': error_msg,
                    'traceback': traceback_info
                }
            }
            
            self.error_log.append({
                'task_id': task_id,
                'error': error_msg,
                'traceback': traceback_info,
                'timestamp': datetime.now().isoformat()
            })
        
        finally:
            # Restore stdout
            sys.stdout = old_stdout
        
        # Store result
        self.execution_results[task_id] = result
        return result
    
    def _capture_print(self, *args, **kwargs):
        """Custom print function to capture output"""
        print(*args, **kwargs, file=sys.stdout)
    
    def _capture_plots(self) -> List[Dict[str, Any]]:
        """Capture any matplotlib plots that were created"""
        plots = []
        
        try:
            # Get current figure
            fig = plt.gcf()
            if fig.get_axes():
                # Convert plot to base64 string
                import base64
                from io import BytesIO
                
                buffer = BytesIO()
                fig.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
                buffer.seek(0)
                
                plot_data = base64.b64encode(buffer.getvalue()).decode()
                plots.append({
                    'type': 'matplotlib',
                    'data': plot_data,
                    'title': fig._suptitle.get_text() if fig._suptitle else 'Analysis Plot'
                })
                
                # Clear the figure
                plt.close(fig)
        except Exception as e:
            print(f"Error capturing plot: {e}")
        
        return plots
    
    def _extract_dataframes(self, exec_locals: Dict[str, Any]) -> Dict[str, Any]:
        """Extract pandas DataFrames from execution locals"""
        dataframes = {}
        
        for var_name, var_value in exec_locals.items():
            if isinstance(var_value, pd.DataFrame):
                # Convert DataFrame to JSON-serializable format
                df_info = {
                    'shape': var_value.shape,
                    'columns': list(var_value.columns),
                    'dtypes': {col: str(dtype) for col, dtype in var_value.dtypes.items()},
                    'head': var_value.head().to_dict('records'),
                    'tail': var_value.tail().to_dict('records'),
                    'describe': var_value.describe().to_dict() if not var_value.empty else {}
                }
                dataframes[var_name] = df_info
        
        return dataframes
    
    def _extract_summary_stats(self, exec_locals: Dict[str, Any]) -> Dict[str, Any]:
        """Extract summary statistics from execution"""
        summary_stats = {}
        
        # Look for common statistical variables
        for var_name, var_value in exec_locals.items():
            if isinstance(var_value, (int, float, np.number)):
                summary_stats[var_name] = float(var_value)
            elif isinstance(var_value, (list, tuple, np.ndarray)):
                if len(var_value) < 100:  # Only include small arrays
                    summary_stats[var_name] = [float(x) if isinstance(x, (int, float, np.number)) else str(x) for x in var_value]
        
        return summary_stats
    
    def get_execution_result(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get execution result by task ID"""
        return self.execution_results.get(task_id)
    
    def get_error_log(self) -> List[Dict[str, Any]]:
        """Get error log"""
        return self.error_log
    
    def clear_results(self, task_id: Optional[str] = None):
        """Clear execution results"""
        if task_id:
            self.execution_results.pop(task_id, None)
        else:
            self.execution_results.clear()
            self.error_log.clear()
    
    def validate_data_access(self, code: str, allowed_files: List[str]) -> bool:
        """Validate that code only accesses allowed files"""
        import re
        
        # Check for file access patterns
        file_access_patterns = [
            r'pd\.read_excel\([\'"]([^\'"]+)[\'"]',
            r'pd\.read_csv\([\'"]([^\'"]+)[\'"]',
            r'open\([\'"]([^\'"]+)[\'"]'
        ]
        
        for pattern in file_access_patterns:
            matches = re.findall(pattern, code)
            for match in matches:
                if match not in allowed_files:
                    return False
        
        return True
    
    def get_memory_usage(self) -> Dict[str, Any]:
        """Get memory usage information"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        
        return {
            'rss': memory_info.rss,  # Resident Set Size
            'vms': memory_info.vms,  # Virtual Memory Size
            'percent': process.memory_percent()
        }

