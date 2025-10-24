import React, { useState, useEffect } from 'react';
import { apiService, ExecutionResult } from '../services/api';

interface AnalysisResultsProps {
  taskId: string | null;
  onError: (error: string) => void;
}

const AnalysisResults: React.FC<AnalysisResultsProps> = ({ taskId, onError }) => {
  const [result, setResult] = useState<ExecutionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [trace, setTrace] = useState<any>(null);

  useEffect(() => {
    if (taskId) {
      loadResults();
    }
  }, [taskId]);

  const loadResults = async () => {
    if (!taskId) return;

    try {
      setLoading(true);
      const executionResult = await apiService.getResults(taskId);
      setResult(executionResult);

      // Load trace if available
      try {
        const traceResult = await apiService.getTrace(taskId);
        setTrace(traceResult);
      } catch (traceError) {
        console.warn('Could not load trace:', traceError);
      }
    } catch (error: any) {
      console.error('Error loading results:', error);
      onError(error.response?.data?.message || 'Failed to load results');
    } finally {
      setLoading(false);
    }
  };

  const renderDataFrame = (name: string, df: any) => {
    return (
      <div key={name} className="dataframe-section">
        <h4>DataFrame: {name}</h4>
        <div className="dataframe-info">
          <span className="shape">Shape: {df.shape[0]} rows × {df.shape[1]} columns</span>
        </div>
        
        {df.head && df.head.length > 0 && (
          <div className="dataframe-preview">
            <h5>Preview (first 5 rows):</h5>
            <div className="table-container">
              <table className="data-table">
                <thead>
                  <tr>
                    {df.columns.map((col: string) => (
                      <th key={col}>{col}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {df.head.slice(0, 5).map((row: any, index: number) => (
                    <tr key={index}>
                      {df.columns.map((col: string) => (
                        <td key={col}>{row[col]}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {df.describe && Object.keys(df.describe).length > 0 && (
          <div className="dataframe-stats">
            <h5>Summary Statistics:</h5>
            <div className="table-container">
              <table className="stats-table">
                <thead>
                  <tr>
                    <th>Metric</th>
                    {Object.keys(df.describe).map(col => (
                      <th key={col}>{col}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {Object.keys(df.describe[Object.keys(df.describe)[0]] || {}).map(metric => (
                    <tr key={metric}>
                      <td>{metric}</td>
                      {Object.keys(df.describe).map(col => (
                        <td key={col}>{df.describe[col][metric]?.toFixed(2) || 'N/A'}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    );
  };

  const renderPlot = (plot: any, index: number) => {
    return (
      <div key={index} className="plot-section">
        <h4>{plot.title || `Plot ${index + 1}`}</h4>
        <div className="plot-container">
          <img 
            src={`data:image/png;base64,${plot.data}`} 
            alt={plot.title || `Analysis plot ${index + 1}`}
            className="plot-image"
          />
        </div>
      </div>
    );
  };

  if (!taskId) {
    return (
      <div className="analysis-results">
        <div className="no-results">
          <p>No analysis results to display</p>
          <p>Submit a query to see results here</p>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="analysis-results">
        <div className="loading">Loading analysis results...</div>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="analysis-results">
        <div className="error">No results found for this task</div>
      </div>
    );
  }

  return (
    <div className="analysis-results">
      <div className="results-header">
        <h3>Analysis Results</h3>
        <div className="result-status">
          <span className={`status-badge ${result.status}`}>
            {result.status === 'success' ? '✅ Success' : '❌ Error'}
          </span>
          <span className="execution-time">
            {new Date(result.execution_time).toLocaleString()}
          </span>
        </div>
      </div>

      {result.status === 'error' && result.error && (
        <div className="error-section">
          <h4>Execution Error</h4>
          <div className="error-message">
            <strong>Error:</strong> {result.error.message}
          </div>
          {result.error.traceback && (
            <details className="error-traceback">
              <summary>Traceback</summary>
              <pre>{result.error.traceback}</pre>
            </details>
          )}
        </div>
      )}

      {result.output && (
        <div className="output-section">
          <h4>Analysis Output</h4>
          <pre className="output-text">{result.output}</pre>
        </div>
      )}

      {result.dataframes && Object.keys(result.dataframes).length > 0 && (
        <div className="dataframes-section">
          <h4>DataFrames</h4>
          {Object.entries(result.dataframes).map(([name, df]) => 
            renderDataFrame(name, df)
          )}
        </div>
      )}

      {result.plots && result.plots.length > 0 && (
        <div className="plots-section">
          <h4>Visualizations</h4>
          {result.plots.map((plot, index) => renderPlot(plot, index))}
        </div>
      )}

      {result.summary_stats && Object.keys(result.summary_stats).length > 0 && (
        <div className="summary-stats-section">
          <h4>Summary Statistics</h4>
          <div className="stats-grid">
            {Object.entries(result.summary_stats).map(([key, value]) => (
              <div key={key} className="stat-item">
                <span className="stat-label">{key}:</span>
                <span className="stat-value">{JSON.stringify(value)}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {trace && (
        <div className="trace-section">
          <h4>Data Lineage</h4>
          <div className="trace-content">
            <pre>{trace.lineage_report || 'No lineage information available'}</pre>
          </div>
        </div>
      )}

      <style jsx>{`
        .analysis-results {
          background: white;
          border-radius: 8px;
          box-shadow: 0 2px 4px rgba(0,0,0,0.1);
          overflow: hidden;
        }

        .results-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 20px;
          background: #f8f9fa;
          border-bottom: 1px solid #dee2e6;
        }

        .results-header h3 {
          margin: 0;
          color: #495057;
        }

        .result-status {
          display: flex;
          align-items: center;
          gap: 15px;
        }

        .status-badge {
          padding: 4px 12px;
          border-radius: 12px;
          font-size: 12px;
          font-weight: 500;
        }

        .status-badge.success {
          background: #d4edda;
          color: #155724;
        }

        .status-badge.error {
          background: #f8d7da;
          color: #721c24;
        }

        .execution-time {
          font-size: 12px;
          color: #6c757d;
        }

        .error-section {
          padding: 20px;
          background: #f8d7da;
          border-left: 4px solid #dc3545;
        }

        .error-section h4 {
          margin: 0 0 10px 0;
          color: #721c24;
        }

        .error-message {
          color: #721c24;
          margin-bottom: 10px;
        }

        .error-traceback {
          margin-top: 10px;
        }

        .error-traceback summary {
          cursor: pointer;
          color: #721c24;
          font-weight: 500;
        }

        .error-traceback pre {
          background: #f1f3f4;
          padding: 10px;
          border-radius: 4px;
          overflow-x: auto;
          font-size: 12px;
        }

        .output-section,
        .dataframes-section,
        .plots-section,
        .summary-stats-section,
        .trace-section {
          padding: 20px;
          border-bottom: 1px solid #f1f3f4;
        }

        .output-section h4,
        .dataframes-section h4,
        .plots-section h4,
        .summary-stats-section h4,
        .trace-section h4 {
          margin: 0 0 15px 0;
          color: #495057;
        }

        .output-text {
          background: #f8f9fa;
          padding: 15px;
          border-radius: 4px;
          overflow-x: auto;
          font-family: 'Courier New', monospace;
          font-size: 14px;
          line-height: 1.4;
        }

        .dataframe-section {
          margin-bottom: 20px;
          padding: 15px;
          background: #f8f9fa;
          border-radius: 6px;
        }

        .dataframe-section h4 {
          margin: 0 0 10px 0;
          color: #007bff;
        }

        .dataframe-info {
          margin-bottom: 15px;
        }

        .shape {
          font-size: 14px;
          color: #6c757d;
          font-weight: 500;
        }

        .table-container {
          overflow-x: auto;
          margin: 10px 0;
        }

        .data-table,
        .stats-table {
          width: 100%;
          border-collapse: collapse;
          font-size: 14px;
        }

        .data-table th,
        .data-table td,
        .stats-table th,
        .stats-table td {
          padding: 8px 12px;
          text-align: left;
          border: 1px solid #dee2e6;
        }

        .data-table th,
        .stats-table th {
          background: #f8f9fa;
          font-weight: 600;
          color: #495057;
        }

        .data-table td,
        .stats-table td {
          color: #212529;
        }

        .plot-container {
          text-align: center;
          margin: 15px 0;
        }

        .plot-image {
          max-width: 100%;
          height: auto;
          border-radius: 4px;
          box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        .stats-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 10px;
        }

        .stat-item {
          display: flex;
          justify-content: space-between;
          padding: 8px 12px;
          background: #f8f9fa;
          border-radius: 4px;
        }

        .stat-label {
          font-weight: 500;
          color: #495057;
        }

        .stat-value {
          color: #212529;
          font-family: 'Courier New', monospace;
        }

        .trace-content {
          background: #f8f9fa;
          padding: 15px;
          border-radius: 4px;
          overflow-x: auto;
        }

        .trace-content pre {
          margin: 0;
          font-size: 14px;
          line-height: 1.4;
        }

        .no-results,
        .loading,
        .error {
          padding: 40px;
          text-align: center;
          color: #6c757d;
        }

        .error {
          color: #dc3545;
        }
      `}</style>
    </div>
  );
};

export default AnalysisResults;

