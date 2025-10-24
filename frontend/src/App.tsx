import React, { useState, useEffect } from 'react';
import './App.css';
import VoiceInput from './components/VoiceInput';
import QueryInput from './components/QueryInput';
import FileExplorer from './components/FileExplorer';
import AnalysisResults from './components/AnalysisResults';
import CodeViewer from './components/CodeViewer';
import { apiService, QueryResult, ExecutionResult, FileMetadata } from './services/api';

function App() {
  const [selectedFile, setSelectedFile] = useState<FileMetadata | null>(null);
  const [queryResult, setQueryResult] = useState<QueryResult | null>(null);
  const [executionResult, setExecutionResult] = useState<ExecutionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'query' | 'files' | 'results'>('query');

  // Handle voice transcription
  const handleVoiceTranscription = (transcription: string) => {
    setError(null);
    // The transcription will be handled by QueryInput component
  };

  // Handle query processing
  const handleQueryResult = (result: QueryResult) => {
    setQueryResult(result);
    setError(null);
    setActiveTab('results');
  };

  // Handle file selection
  const handleFileSelect = (file: FileMetadata) => {
    setSelectedFile(file);
    setError(null);
  };

  // Handle errors
  const handleError = (errorMessage: string) => {
    setError(errorMessage);
    setLoading(false);
  };

  // Handle loading state
  const handleLoading = (isLoading: boolean) => {
    setLoading(isLoading);
  };

  // Execute generated code
  const handleExecuteCode = async (code: string) => {
    if (!queryResult?.task_id) {
      setError('No task ID available for execution');
      return;
    }

    try {
      setLoading(true);
      const result = await apiService.executeCode(code, queryResult.task_id);
      setExecutionResult(result);
      setError(null);
    } catch (error: any) {
      console.error('Error executing code:', error);
      setError(error.response?.data?.message || 'Failed to execute code');
    } finally {
      setLoading(false);
    }
  };

  // Clear all results
  const clearResults = () => {
    setQueryResult(null);
    setExecutionResult(null);
    setError(null);
  };

  return (
    <div className="App">
      <header className="app-header">
        <h1>📊 Excel AI Agent</h1>
        <p>Intelligent data analysis with natural language and voice input</p>
      </header>

      <div className="app-container">
        <div className="sidebar">
          <div className="tab-navigation">
            <button
              className={`tab-button ${activeTab === 'query' ? 'active' : ''}`}
              onClick={() => setActiveTab('query')}
            >
              💬 Query
            </button>
            <button
              className={`tab-button ${activeTab === 'files' ? 'active' : ''}`}
              onClick={() => setActiveTab('files')}
            >
              📁 Files
            </button>
            <button
              className={`tab-button ${activeTab === 'results' ? 'active' : ''}`}
              onClick={() => setActiveTab('results')}
            >
              📈 Results
            </button>
          </div>

          {activeTab === 'query' && (
            <div className="tab-content">
              <VoiceInput
                onTranscription={handleVoiceTranscription}
                onError={handleError}
              />
              <QueryInput
                onQueryResult={handleQueryResult}
                onError={handleError}
                onLoading={handleLoading}
              />
            </div>
          )}

          {activeTab === 'files' && (
            <div className="tab-content">
              <FileExplorer
                onFileSelect={handleFileSelect}
                onError={handleError}
              />
            </div>
          )}

          {activeTab === 'results' && (
            <div className="tab-content">
              <AnalysisResults
                taskId={queryResult?.task_id || null}
                onError={handleError}
              />
            </div>
          )}
        </div>

        <div className="main-content">
          {error && (
            <div className="error-banner">
              <span className="error-icon">⚠️</span>
              <span className="error-message">{error}</span>
              <button onClick={() => setError(null)} className="error-close">
                ×
              </button>
            </div>
          )}

          {loading && (
            <div className="loading-banner">
              <span className="loading-spinner">⏳</span>
              <span className="loading-message">Processing your request...</span>
            </div>
          )}

          {queryResult && (
            <div className="query-analysis">
              <div className="analysis-section">
                <h3>Query Understanding</h3>
                <div className="analysis-content">
                  <p><strong>Intent:</strong> {queryResult.query_understanding.intent}</p>
                  <p><strong>Complexity:</strong> {queryResult.query_understanding.complexity}</p>
                  <p><strong>Output Format:</strong> {queryResult.query_understanding.output_format}</p>
                </div>
              </div>

              <div className="analysis-section">
                <h3>Selected Files</h3>
                <div className="selected-files">
                  {queryResult.selected_files.map((file, index) => (
                    <div key={index} className="selected-file">
                      <span className="file-icon">📊</span>
                      <span className="file-name">{file.file_id}</span>
                      <span className="confidence">({(file.confidence * 100).toFixed(1)}% confidence)</span>
                    </div>
                  ))}
                </div>
              </div>

              <CodeViewer
                code={queryResult.generated_code}
                onExecute={handleExecuteCode}
                onError={handleError}
              />

              {executionResult && (
                <div className="execution-result">
                  <h3>Execution Result</h3>
                  <div className={`result-status ${executionResult.status}`}>
                    {executionResult.status === 'success' ? '✅ Success' : '❌ Error'}
                  </div>
                  {executionResult.output && (
                    <pre className="execution-output">{executionResult.output}</pre>
                  )}
                </div>
              )}
            </div>
          )}

          {!queryResult && (
            <div className="welcome-content">
              <div className="welcome-card">
                <h2>Welcome to Excel AI Agent</h2>
                <p>Get started by:</p>
                <ul>
                  <li>📁 Upload Excel files to your knowledge base</li>
                  <li>💬 Ask questions about your data in natural language</li>
                  <li>🎤 Use voice input for hands-free analysis</li>
                  <li>📊 View results with full data traceability</li>
                </ul>
                <div className="quick-actions">
                  <button
                    onClick={() => setActiveTab('files')}
                    className="action-button"
                  >
                    Upload Files
                  </button>
                  <button
                    onClick={() => setActiveTab('query')}
                    className="action-button"
                  >
                    Start Analysis
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      <style jsx>{`
        .App {
          min-height: 100vh;
          background: #f8f9fa;
        }

        .app-header {
          background: linear-gradient(135deg, #007bff, #0056b3);
          color: white;
          padding: 20px;
          text-align: center;
        }

        .app-header h1 {
          margin: 0 0 10px 0;
          font-size: 2.5rem;
          font-weight: 700;
        }

        .app-header p {
          margin: 0;
          font-size: 1.1rem;
          opacity: 0.9;
        }

        .app-container {
          display: flex;
          min-height: calc(100vh - 120px);
        }

        .sidebar {
          width: 400px;
          background: white;
          border-right: 1px solid #dee2e6;
          display: flex;
          flex-direction: column;
        }

        .tab-navigation {
          display: flex;
          background: #f8f9fa;
          border-bottom: 1px solid #dee2e6;
        }

        .tab-button {
          flex: 1;
          padding: 15px 10px;
          border: none;
          background: transparent;
          cursor: pointer;
          font-size: 14px;
          font-weight: 500;
          transition: all 0.3s ease;
        }

        .tab-button:hover {
          background: #e9ecef;
        }

        .tab-button.active {
          background: #007bff;
          color: white;
        }

        .tab-content {
          flex: 1;
          overflow-y: auto;
          padding: 20px;
        }

        .main-content {
          flex: 1;
          padding: 20px;
          overflow-y: auto;
        }

        .error-banner {
          display: flex;
          align-items: center;
          gap: 10px;
          padding: 12px 16px;
          background: #f8d7da;
          color: #721c24;
          border: 1px solid #f5c6cb;
          border-radius: 6px;
          margin-bottom: 20px;
        }

        .error-icon {
          font-size: 18px;
        }

        .error-message {
          flex: 1;
        }

        .error-close {
          background: none;
          border: none;
          color: #721c24;
          font-size: 20px;
          cursor: pointer;
          padding: 0;
          width: 24px;
          height: 24px;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .loading-banner {
          display: flex;
          align-items: center;
          gap: 10px;
          padding: 12px 16px;
          background: #d1ecf1;
          color: #0c5460;
          border: 1px solid #bee5eb;
          border-radius: 6px;
          margin-bottom: 20px;
        }

        .loading-spinner {
          font-size: 18px;
          animation: spin 1s linear infinite;
        }

        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }

        .query-analysis {
          background: white;
          border-radius: 8px;
          box-shadow: 0 2px 4px rgba(0,0,0,0.1);
          overflow: hidden;
        }

        .analysis-section {
          padding: 20px;
          border-bottom: 1px solid #f1f3f4;
        }

        .analysis-section h3 {
          margin: 0 0 15px 0;
          color: #495057;
        }

        .analysis-content p {
          margin: 8px 0;
          color: #6c757d;
        }

        .selected-files {
          display: flex;
          flex-direction: column;
          gap: 8px;
        }

        .selected-file {
          display: flex;
          align-items: center;
          gap: 10px;
          padding: 8px 12px;
          background: #f8f9fa;
          border-radius: 4px;
        }

        .file-icon {
          font-size: 16px;
        }

        .file-name {
          flex: 1;
          font-weight: 500;
        }

        .confidence {
          font-size: 12px;
          color: #6c757d;
        }

        .execution-result {
          padding: 20px;
        }

        .execution-result h3 {
          margin: 0 0 15px 0;
          color: #495057;
        }

        .result-status {
          padding: 8px 16px;
          border-radius: 4px;
          font-weight: 500;
          margin-bottom: 15px;
          display: inline-block;
        }

        .result-status.success {
          background: #d4edda;
          color: #155724;
        }

        .result-status.error {
          background: #f8d7da;
          color: #721c24;
        }

        .execution-output {
          background: #f8f9fa;
          padding: 15px;
          border-radius: 4px;
          overflow-x: auto;
          font-family: 'Courier New', monospace;
          font-size: 14px;
          line-height: 1.4;
        }

        .welcome-content {
          display: flex;
          justify-content: center;
          align-items: center;
          min-height: 400px;
        }

        .welcome-card {
          background: white;
          padding: 40px;
          border-radius: 12px;
          box-shadow: 0 4px 6px rgba(0,0,0,0.1);
          text-align: center;
          max-width: 500px;
        }

        .welcome-card h2 {
          margin: 0 0 20px 0;
          color: #495057;
        }

        .welcome-card p {
          margin: 0 0 20px 0;
          color: #6c757d;
          font-size: 16px;
        }

        .welcome-card ul {
          text-align: left;
          margin: 0 0 30px 0;
          padding-left: 20px;
        }

        .welcome-card li {
          margin: 8px 0;
          color: #495057;
        }

        .quick-actions {
          display: flex;
          gap: 15px;
          justify-content: center;
        }

        .action-button {
          padding: 12px 24px;
          background: #007bff;
          color: white;
          border: none;
          border-radius: 6px;
          font-size: 16px;
          font-weight: 500;
          cursor: pointer;
          transition: background-color 0.3s ease;
        }

        .action-button:hover {
          background: #0056b3;
        }
      `}</style>
    </div>
  );
}

export default App;