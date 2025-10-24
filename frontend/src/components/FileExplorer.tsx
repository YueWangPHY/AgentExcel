import React, { useState, useEffect } from 'react';
import { apiService, FileMetadata } from '../services/api';

interface FileExplorerProps {
  onFileSelect: (file: FileMetadata) => void;
  onError: (error: string) => void;
}

const FileExplorer: React.FC<FileExplorerProps> = ({ onFileSelect, onError }) => {
  const [files, setFiles] = useState<FileMetadata[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [selectedFile, setSelectedFile] = useState<FileMetadata | null>(null);

  useEffect(() => {
    loadFiles();
  }, []);

  const loadFiles = async () => {
    try {
      setLoading(true);
      const fileList = await apiService.getFiles();
      setFiles(fileList);
    } catch (error: any) {
      console.error('Error loading files:', error);
      onError(error.response?.data?.message || 'Failed to load files');
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    // Validate file type
    const allowedTypes = ['.xlsx', '.xls', '.csv'];
    const fileExtension = '.' + file.name.split('.').pop()?.toLowerCase();
    
    if (!allowedTypes.includes(fileExtension)) {
      onError('Please upload Excel (.xlsx, .xls) or CSV files only');
      return;
    }

    try {
      setUploading(true);
      const result = await apiService.uploadFile(file);
      console.log('File uploaded:', result);
      
      // Reload files list
      await loadFiles();
      
      // Select the newly uploaded file
      if (result.file_id) {
        const newFile = files.find(f => f.id === result.file_id) || result.metadata;
        if (newFile) {
          setSelectedFile(newFile);
          onFileSelect(newFile);
        }
      }
    } catch (error: any) {
      console.error('Error uploading file:', error);
      onError(error.response?.data?.message || 'Failed to upload file');
    } finally {
      setUploading(false);
    }
  };

  const handleFileClick = (file: FileMetadata) => {
    setSelectedFile(file);
    onFileSelect(file);
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const formatDate = (dateString: string): string => {
    return new Date(dateString).toLocaleDateString();
  };

  if (loading) {
    return (
      <div className="file-explorer">
        <div className="loading">Loading files...</div>
      </div>
    );
  }

  return (
    <div className="file-explorer">
      <div className="file-explorer-header">
        <h3>Knowledge Base Files</h3>
        <div className="file-actions">
          <label className="upload-button">
            {uploading ? 'Uploading...' : 'Upload File'}
            <input
              type="file"
              accept=".xlsx,.xls,.csv"
              onChange={handleFileUpload}
              disabled={uploading}
              style={{ display: 'none' }}
            />
          </label>
          <button onClick={loadFiles} className="refresh-button">
            Refresh
          </button>
        </div>
      </div>

      <div className="files-list">
        {files.length === 0 ? (
          <div className="no-files">
            <p>No files in knowledge base</p>
            <p>Upload Excel or CSV files to get started</p>
          </div>
        ) : (
          files.map((file) => (
            <div
              key={file.id}
              className={`file-item ${selectedFile?.id === file.id ? 'selected' : ''}`}
              onClick={() => handleFileClick(file)}
            >
              <div className="file-info">
                <div className="file-name">
                  <span className="file-icon">
                    {file.file_type === '.csv' ? '📊' : '📈'}
                  </span>
                  {file.name}
                </div>
                <div className="file-meta">
                  <span className="file-size">{formatFileSize(file.size)}</span>
                  <span className="file-date">{formatDate(file.modified)}</span>
                </div>
              </div>
              
              {file.sheets && Object.keys(file.sheets).length > 0 && (
                <div className="file-sheets">
                  <span className="sheets-label">Sheets:</span>
                  <div className="sheets-list">
                    {Object.keys(file.sheets).map((sheetName) => (
                      <span key={sheetName} className="sheet-tag">
                        {sheetName}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))
        )}
      </div>

      <style jsx>{`
        .file-explorer {
          background: white;
          border-radius: 8px;
          box-shadow: 0 2px 4px rgba(0,0,0,0.1);
          overflow: hidden;
        }

        .file-explorer-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 20px;
          background: #f8f9fa;
          border-bottom: 1px solid #dee2e6;
        }

        .file-explorer-header h3 {
          margin: 0;
          color: #495057;
        }

        .file-actions {
          display: flex;
          gap: 10px;
          align-items: center;
        }

        .upload-button {
          padding: 8px 16px;
          background: #007bff;
          color: white;
          border: none;
          border-radius: 4px;
          cursor: pointer;
          font-size: 14px;
          transition: background-color 0.3s ease;
        }

        .upload-button:hover {
          background: #0056b3;
        }

        .refresh-button {
          padding: 8px 16px;
          background: white;
          color: #6c757d;
          border: 1px solid #6c757d;
          border-radius: 4px;
          cursor: pointer;
          font-size: 14px;
          transition: all 0.3s ease;
        }

        .refresh-button:hover {
          background: #6c757d;
          color: white;
        }

        .files-list {
          max-height: 400px;
          overflow-y: auto;
        }

        .file-item {
          padding: 15px 20px;
          border-bottom: 1px solid #f1f3f4;
          cursor: pointer;
          transition: background-color 0.3s ease;
        }

        .file-item:hover {
          background: #f8f9fa;
        }

        .file-item.selected {
          background: #e3f2fd;
          border-left: 4px solid #007bff;
        }

        .file-info {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;
        }

        .file-name {
          display: flex;
          align-items: center;
          gap: 8px;
          font-weight: 500;
          color: #212529;
        }

        .file-icon {
          font-size: 18px;
        }

        .file-meta {
          display: flex;
          gap: 15px;
          font-size: 12px;
          color: #6c757d;
        }

        .file-sheets {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-top: 8px;
        }

        .sheets-label {
          font-size: 12px;
          color: #6c757d;
          font-weight: 500;
        }

        .sheets-list {
          display: flex;
          gap: 4px;
          flex-wrap: wrap;
        }

        .sheet-tag {
          background: #e9ecef;
          color: #495057;
          padding: 2px 8px;
          border-radius: 12px;
          font-size: 11px;
          font-weight: 500;
        }

        .no-files {
          padding: 40px 20px;
          text-align: center;
          color: #6c757d;
        }

        .no-files p {
          margin: 5px 0;
        }

        .loading {
          padding: 40px;
          text-align: center;
          color: #6c757d;
        }
      `}</style>
    </div>
  );
};

export default FileExplorer;

