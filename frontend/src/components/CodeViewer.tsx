import React, { useState } from 'react';

interface CodeViewerProps {
  code: string;
  onExecute?: (code: string) => void;
  onError?: (error: string) => void;
}

const CodeViewer: React.FC<CodeViewerProps> = ({ code, onExecute, onError }) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const [isExecuting, setIsExecuting] = useState(false);

  const handleExecute = async () => {
    if (!onExecute) return;

    try {
      setIsExecuting(true);
      await onExecute(code);
    } catch (error: any) {
      onError?.(error.message || 'Failed to execute code');
    } finally {
      setIsExecuting(false);
    }
  };

  const copyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(code);
      // You could add a toast notification here
    } catch (error) {
      console.error('Failed to copy code:', error);
    }
  };

  return (
    <div className="code-viewer">
      <div className="code-header">
        <h4>Generated Analysis Code</h4>
        <div className="code-actions">
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="toggle-button"
          >
            {isExpanded ? 'Collapse' : 'Expand'}
          </button>
          <button
            onClick={copyToClipboard}
            className="copy-button"
          >
            Copy
          </button>
          {onExecute && (
            <button
              onClick={handleExecute}
              disabled={isExecuting}
              className="execute-button"
            >
              {isExecuting ? 'Executing...' : 'Execute'}
            </button>
          )}
        </div>
      </div>

      <div className={`code-content ${isExpanded ? 'expanded' : 'collapsed'}`}>
        <pre className="code-text">
          <code>{code}</code>
        </pre>
      </div>

      <style jsx>{`
        .code-viewer {
          background: white;
          border-radius: 8px;
          box-shadow: 0 2px 4px rgba(0,0,0,0.1);
          overflow: hidden;
        }

        .code-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 15px 20px;
          background: #f8f9fa;
          border-bottom: 1px solid #dee2e6;
        }

        .code-header h4 {
          margin: 0;
          color: #495057;
        }

        .code-actions {
          display: flex;
          gap: 8px;
        }

        .toggle-button,
        .copy-button,
        .execute-button {
          padding: 6px 12px;
          border: 1px solid #6c757d;
          background: white;
          color: #6c757d;
          border-radius: 4px;
          font-size: 12px;
          cursor: pointer;
          transition: all 0.3s ease;
        }

        .toggle-button:hover,
        .copy-button:hover {
          background: #6c757d;
          color: white;
        }

        .execute-button {
          background: #007bff;
          color: white;
          border-color: #007bff;
        }

        .execute-button:hover:not(:disabled) {
          background: #0056b3;
          border-color: #0056b3;
        }

        .execute-button:disabled {
          background: #6c757d;
          border-color: #6c757d;
          cursor: not-allowed;
        }

        .code-content {
          transition: max-height 0.3s ease;
          overflow: hidden;
        }

        .code-content.collapsed {
          max-height: 200px;
        }

        .code-content.expanded {
          max-height: 600px;
        }

        .code-text {
          margin: 0;
          padding: 20px;
          background: #f8f9fa;
          overflow-x: auto;
          font-family: 'Courier New', 'Monaco', 'Consolas', monospace;
          font-size: 14px;
          line-height: 1.5;
          color: #212529;
        }

        .code-text code {
          background: none;
          padding: 0;
          color: inherit;
        }
      `}</style>
    </div>
  );
};

export default CodeViewer;

