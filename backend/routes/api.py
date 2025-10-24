from flask import Blueprint, request, jsonify, current_app
import os
import uuid
import json
from werkzeug.utils import secure_filename
from typing import Dict, Any
import traceback

# Import services
from services.excel_manager import ExcelManager
from services.indexer import FileIndexer
from services.nlp_processor import NLPProcessor
from services.code_generator import CodeGenerator
from services.executor import CodeExecutor
from services.tracer import ColumnTracer

# Create blueprint
api_bp = Blueprint('api', __name__)

# Initialize services (will be set up in app.py)
excel_manager = None
indexer = None
nlp_processor = None
code_generator = None
code_executor = None
column_tracer = None

def initialize_services():
    """Initialize all services"""
    global excel_manager, indexer, nlp_processor, code_generator, code_executor, column_tracer
    
    knowledge_base_path = current_app.config['KNOWLEDGE_BASE_PATH']
    openai_api_key = current_app.config['OPENAI_API_KEY']
    
    excel_manager = ExcelManager(knowledge_base_path)
    indexer = FileIndexer(excel_manager)
    nlp_processor = NLPProcessor(openai_api_key)
    nlp_processor.set_indexer(indexer)
    code_generator = CodeGenerator(knowledge_base_path)
    code_executor = CodeExecutor()
    column_tracer = ColumnTracer()

@api_bp.route('/files', methods=['GET'])
def get_files():
    """Get list of all Excel files in knowledge base"""
    try:
        if not excel_manager:
            initialize_services()
        
        # Scan knowledge base
        metadata = excel_manager.scan_knowledge_base()
        files = excel_manager.get_all_files()
        
        return jsonify({
            'status': 'success',
            'files': files,
            'total_files': len(files),
            'last_scan': metadata.get('last_scan')
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@api_bp.route('/files/<file_id>', methods=['GET'])
def get_file_metadata(file_id):
    """Get metadata for a specific file"""
    try:
        if not excel_manager:
            initialize_services()
        
        metadata = excel_manager.get_file_metadata(file_id)
        if not metadata:
            return jsonify({
                'status': 'error',
                'message': 'File not found'
            }), 404
        
        return jsonify({
            'status': 'success',
            'file': metadata
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@api_bp.route('/upload', methods=['POST'])
def upload_file():
    """Upload Excel file to knowledge base"""
    try:
        if not excel_manager:
            initialize_services()
        
        if 'file' not in request.files:
            return jsonify({
                'status': 'error',
                'message': 'No file provided'
            }), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({
                'status': 'error',
                'message': 'No file selected'
            }), 400
        
        # Check file extension
        allowed_extensions = current_app.config['UPLOAD_EXTENSIONS']
        if not any(file.filename.lower().endswith(ext) for ext in allowed_extensions):
            return jsonify({
                'status': 'error',
                'message': f'File type not allowed. Allowed: {allowed_extensions}'
            }), 400
        
        # Save file
        filename = secure_filename(file.filename)
        file_path = os.path.join(current_app.config['KNOWLEDGE_BASE_PATH'], filename)
        file.save(file_path)
        
        # Extract metadata
        relative_path = os.path.relpath(file_path, current_app.config['KNOWLEDGE_BASE_PATH'])
        metadata = excel_manager._extract_file_metadata(relative_path)
        
        # Update metadata cache
        excel_manager.metadata['files'][metadata['id']] = metadata
        excel_manager._save_metadata()
        
        return jsonify({
            'status': 'success',
            'message': 'File uploaded successfully',
            'file_id': metadata['id'],
            'metadata': metadata
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@api_bp.route('/query', methods=['POST'])
def process_query():
    """Process natural language query"""
    try:
        if not all([excel_manager, indexer, nlp_processor, code_generator, code_executor]):
            initialize_services()
        
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({
                'status': 'error',
                'message': 'No query provided'
            }), 400
        
        # Step 1: Understand the query
        query_understanding = nlp_processor.understand_query(query)
        
        # Step 2: Get file metadata
        file_metadata = excel_manager.scan_knowledge_base()
        
        # Step 3: Select appropriate files
        file_selection = nlp_processor.select_files(query, file_metadata)
        
        # Step 4: Generate analysis code
        selected_files = file_selection.get('selected_files', [])
        if not selected_files:
            return jsonify({
                'status': 'error',
                'message': 'No suitable files found for analysis'
            }), 400
        
        # Get file schemas for selected files
        file_schemas = {}
        for file_info in selected_files:
            file_id = file_info['file_id']
            file_metadata_item = excel_manager.get_file_metadata(file_id)
            file_schemas[file_id] = file_metadata_item
        
        # Generate code
        generated_code = code_generator.generate_analysis_code(
            query, selected_files, file_schemas, nlp_processor
        )
        
        # Validate code
        validation_result = code_generator.validate_code(generated_code)
        
        # Create task ID
        task_id = str(uuid.uuid4())
        
        return jsonify({
            'status': 'success',
            'task_id': task_id,
            'query_understanding': query_understanding,
            'file_selection': file_selection,
            'generated_code': generated_code,
            'validation': validation_result,
            'selected_files': selected_files
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'traceback': traceback.format_exc()
        }), 500

@api_bp.route('/execute', methods=['POST'])
def execute_code():
    """Execute generated analysis code"""
    try:
        if not code_executor:
            initialize_services()
        
        data = request.get_json()
        code = data.get('code', '')
        task_id = data.get('task_id', str(uuid.uuid4()))
        
        if not code:
            return jsonify({
                'status': 'error',
                'message': 'No code provided'
            }), 400
        
        # Execute code
        execution_result = code_executor.execute_code(code, task_id)
        
        return jsonify({
            'status': 'success',
            'result': execution_result
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'traceback': traceback.format_exc()
        }), 500

@api_bp.route('/results/<task_id>', methods=['GET'])
def get_results(task_id):
    """Get analysis results by task ID"""
    try:
        if not code_executor:
            initialize_services()
        
        result = code_executor.get_execution_result(task_id)
        if not result:
            return jsonify({
                'status': 'error',
                'message': 'Task not found'
            }), 404
        
        return jsonify({
            'status': 'success',
            'result': result
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@api_bp.route('/trace/<task_id>', methods=['GET'])
def get_trace(task_id):
    """Get data lineage trace for a task"""
    try:
        if not all([code_executor, column_tracer]):
            initialize_services()
        
        # Get execution result
        execution_result = code_executor.get_execution_result(task_id)
        if not execution_result:
            return jsonify({
                'status': 'error',
                'message': 'Task not found'
            }), 404
        
        # Get the generated code (this would need to be stored)
        # For now, we'll return a placeholder
        trace_result = {
            'task_id': task_id,
            'lineage_report': 'Data lineage analysis not yet implemented',
            'column_provenance': {},
            'file_dependencies': []
        }
        
        return jsonify({
            'status': 'success',
            'trace': trace_result
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@api_bp.route('/suggest', methods=['GET'])
def suggest_analysis():
    """Get analysis suggestions based on available data"""
    try:
        if not all([excel_manager, nlp_processor]):
            initialize_services()
        
        # Get file metadata
        file_metadata = excel_manager.scan_knowledge_base()
        
        # Generate suggestions
        suggestions = nlp_processor.suggest_analysis(file_metadata)
        
        return jsonify({
            'status': 'success',
            'suggestions': suggestions
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'success',
        'message': 'Excel AI Agent is running',
        'services': {
            'excel_manager': excel_manager is not None,
            'indexer': indexer is not None,
            'nlp_processor': nlp_processor is not None,
            'code_generator': code_generator is not None,
            'code_executor': code_executor is not None,
            'column_tracer': column_tracer is not None
        }
    })

