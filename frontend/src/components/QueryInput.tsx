import React, { useState } from 'react';
import { apiService, QueryResult } from '../services/api';

interface QueryInputProps {
  onQueryResult: (result: QueryResult) => void;
  onError: (error: string) => void;
  onLoading: (loading: boolean) => void;
}

const QueryInput: React.FC<QueryInputProps> = ({ onQueryResult, onError, onLoading }) => {
  const [query, setQuery] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!query.trim()) {
      onError('Please enter a query');
      return;
    }

    setIsProcessing(true);
    onLoading(true);

    try {
      const result = await apiService.processQuery(query);
      onQueryResult(result);
    } catch (error: any) {
      console.error('Query processing error:', error);
      onError(error.response?.data?.message || error.message || 'Failed to process query');
    } finally {
      setIsProcessing(false);
      onLoading(false);
    }
  };

  const handleVoiceTranscription = (transcription: string) => {
    setQuery(transcription);
  };

  return (
    <div className="query-input">
      <form onSubmit={handleSubmit} className="query-form">
        <div className="input-group">
          <label htmlFor="query-input" className="input-label">
            Ask a question about your data:
          </label>
          <textarea
            id="query-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g., 'Show me the sales trends for the last quarter' or 'What are the top performing products?'"
            className="query-textarea"
            rows={3}
            disabled={isProcessing}
          />
        </div>
        
        <div className="form-actions">
          <button
            type="submit"
            disabled={isProcessing || !query.trim()}
            className="submit-button"
          >
            {isProcessing ? 'Processing...' : 'Analyze Data'}
          </button>
          
          <button
            type="button"
            onClick={() => setQuery('')}
            disabled={isProcessing}
            className="clear-button"
          >
            Clear
          </button>
        </div>
      </form>

      <style jsx>{`
        .query-input {
          margin: 20px 0;
        }

        .query-form {
          background: white;
          padding: 20px;
          border-radius: 8px;
          box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        .input-group {
          margin-bottom: 15px;
        }

        .input-label {
          display: block;
          margin-bottom: 8px;
          font-weight: 500;
          color: #495057;
        }

        .query-textarea {
          width: 100%;
          padding: 12px;
          border: 1px solid #ced4da;
          border-radius: 6px;
          font-size: 16px;
          line-height: 1.5;
          resize: vertical;
          min-height: 80px;
          font-family: inherit;
        }

        .query-textarea:focus {
          outline: none;
          border-color: #007bff;
          box-shadow: 0 0 0 2px rgba(0,123,255,0.25);
        }

        .query-textarea:disabled {
          background-color: #e9ecef;
          cursor: not-allowed;
        }

        .form-actions {
          display: flex;
          gap: 10px;
          justify-content: flex-end;
        }

        .submit-button {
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

        .submit-button:hover:not(:disabled) {
          background: #0056b3;
        }

        .submit-button:disabled {
          background: #6c757d;
          cursor: not-allowed;
        }

        .clear-button {
          padding: 12px 20px;
          background: white;
          color: #6c757d;
          border: 1px solid #6c757d;
          border-radius: 6px;
          font-size: 16px;
          cursor: pointer;
          transition: all 0.3s ease;
        }

        .clear-button:hover:not(:disabled) {
          background: #6c757d;
          color: white;
        }

        .clear-button:disabled {
          cursor: not-allowed;
          opacity: 0.6;
        }
      `}</style>
    </div>
  );
};

export default QueryInput;

