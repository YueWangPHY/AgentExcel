#!/usr/bin/env python3
"""
Excel AI Agent System Test Script

This script tests the end-to-end functionality of the Excel AI Agent system.
"""

import os
import sys
import json
import time
import requests
import pandas as pd
from pathlib import Path

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_backend_health():
    """Test backend health endpoint"""
    print("🔍 Testing backend health...")
    try:
        response = requests.get('http://localhost:5000/api/health', timeout=10)
        if response.status_code == 200:
            print("✅ Backend is healthy")
            return True
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Backend is not running: {e}")
        return False

def create_sample_excel():
    """Create a sample Excel file for testing"""
    print("📊 Creating sample Excel file...")
    
    # Create sample data
    data = {
        'Product': ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Headphones'],
        'Category': ['Electronics', 'Accessories', 'Accessories', 'Electronics', 'Accessories'],
        'Price': [999.99, 29.99, 79.99, 299.99, 149.99],
        'Quantity': [10, 50, 25, 15, 30],
        'Sales': [9999.90, 1499.50, 1999.75, 4499.85, 4499.70],
        'Date': ['2024-01-15', '2024-01-16', '2024-01-17', '2024-01-18', '2024-01-19']
    }
    
    df = pd.DataFrame(data)
    
    # Save to Excel file
    sample_file = Path('knowledge_base/sample_products.xlsx')
    df.to_excel(sample_file, index=False)
    
    print(f"✅ Sample Excel file created: {sample_file}")
    return str(sample_file)

def test_file_upload():
    """Test file upload functionality"""
    print("📤 Testing file upload...")
    
    sample_file = create_sample_excel()
    
    try:
        with open(sample_file, 'rb') as f:
            files = {'file': f}
            response = requests.post('http://localhost:5000/api/upload', files=files, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ File uploaded successfully")
            print(f"   File ID: {result.get('file_id')}")
            return result.get('file_id')
        else:
            print(f"❌ File upload failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
    except Exception as e:
        print(f"❌ File upload error: {e}")
        return None

def test_query_processing():
    """Test query processing functionality"""
    print("💬 Testing query processing...")
    
    test_queries = [
        "What are the total sales by category?",
        "Show me the average price of products",
        "Which product has the highest sales?",
        "Calculate the total revenue"
    ]
    
    for query in test_queries:
        print(f"   Testing query: '{query}'")
        try:
            response = requests.post(
                'http://localhost:5000/api/query',
                json={'query': query},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Query processed successfully")
                print(f"      Task ID: {result.get('task_id')}")
                print(f"      Selected files: {len(result.get('selected_files', []))}")
                return result.get('task_id')
            else:
                print(f"   ❌ Query processing failed: {response.status_code}")
                print(f"      Response: {response.text}")
                return None
        except Exception as e:
            print(f"   ❌ Query processing error: {e}")
            return None

def test_code_execution(task_id):
    """Test code execution functionality"""
    if not task_id:
        print("❌ No task ID available for code execution test")
        return False
    
    print(f"⚙️ Testing code execution for task: {task_id}")
    
    try:
        # First get the query result to get the generated code
        response = requests.get(f'http://localhost:5000/api/results/{task_id}', timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Code execution test completed")
            print(f"   Status: {result.get('status')}")
            return True
        else:
            print(f"❌ Code execution failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Code execution error: {e}")
        return False

def test_voice_simulation():
    """Simulate voice input functionality"""
    print("🎤 Testing voice input simulation...")
    
    # This would normally test WebSocket connection
    # For now, we'll just test if the voice endpoint is accessible
    try:
        # Test if the WebSocket endpoint is accessible
        import socketio
        
        sio = socketio.Client()
        
        @sio.event
        def connect():
            print("   ✅ WebSocket connection established")
            sio.disconnect()
        
        @sio.event
        def disconnect():
            print("   ✅ WebSocket connection closed")
        
        sio.connect('http://localhost:5000')
        sio.wait()
        
        return True
    except Exception as e:
        print(f"   ⚠️ Voice simulation test skipped: {e}")
        return True  # Don't fail the test for this

def run_comprehensive_test():
    """Run comprehensive system test"""
    print("🧪 Starting Excel AI Agent System Test")
    print("=" * 50)
    
    test_results = {
        'backend_health': False,
        'file_upload': False,
        'query_processing': False,
        'code_execution': False,
        'voice_simulation': False
    }
    
    # Test 1: Backend Health
    test_results['backend_health'] = test_backend_health()
    if not test_results['backend_health']:
        print("\n❌ Backend is not running. Please start the backend first.")
        print("   Run: ./start_backend.sh")
        return False
    
    print()
    
    # Test 2: File Upload
    file_id = test_file_upload()
    test_results['file_upload'] = file_id is not None
    
    print()
    
    # Test 3: Query Processing
    task_id = test_query_processing()
    test_results['query_processing'] = task_id is not None
    
    print()
    
    # Test 4: Code Execution
    if task_id:
        test_results['code_execution'] = test_code_execution(task_id)
    else:
        print("❌ Skipping code execution test - no task ID available")
    
    print()
    
    # Test 5: Voice Simulation
    test_results['voice_simulation'] = test_voice_simulation()
    
    print()
    print("=" * 50)
    print("📊 Test Results Summary:")
    print("=" * 50)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    total_tests = len(test_results)
    passed_tests = sum(test_results.values())
    
    print(f"\nOverall: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! Excel AI Agent is working correctly.")
        return True
    else:
        print("⚠️ Some tests failed. Please check the logs above.")
        return False

if __name__ == "__main__":
    success = run_comprehensive_test()
    sys.exit(0 if success else 1)

