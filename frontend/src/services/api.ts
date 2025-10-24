import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const api = axios.create({
  baseURL: API_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    console.log(`Making ${config.method?.toUpperCase()} request to ${config.url}`);
    return config;
  },
  (error) => {
    console.error('Request error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    console.log(`Received response from ${response.config.url}:`, response.status);
    return response;
  },
  (error) => {
    console.error('Response error:', error);
    return Promise.reject(error);
  }
);

export interface FileMetadata {
  id: string;
  name: string;
  path: string;
  size: number;
  modified: string;
  sheets: Record<string, any>;
  file_type: string;
}

export interface QueryResult {
  task_id: string;
  query_understanding: any;
  file_selection: any;
  generated_code: string;
  validation: any;
  selected_files: any[];
}

export interface ExecutionResult {
  task_id: string;
  status: 'success' | 'error';
  output: string;
  dataframes: Record<string, any>;
  summary_stats: Record<string, any>;
  plots: any[];
  execution_time: string;
  error?: any;
}

export const apiService = {
  // File operations
  async getFiles(): Promise<FileMetadata[]> {
    const response = await api.get('/api/files');
    return response.data.files;
  },

  async getFileMetadata(fileId: string): Promise<FileMetadata> {
    const response = await api.get(`/api/files/${fileId}`);
    return response.data.file;
  },

  async uploadFile(file: File): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/api/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Query operations
  async processQuery(query: string): Promise<QueryResult> {
    const response = await api.post('/api/query', { query });
    return response.data;
  },

  async executeCode(code: string, taskId: string): Promise<ExecutionResult> {
    const response = await api.post('/api/execute', { code, task_id: taskId });
    return response.data.result;
  },

  async getResults(taskId: string): Promise<ExecutionResult> {
    const response = await api.get(`/api/results/${taskId}`);
    return response.data.result;
  },

  async getTrace(taskId: string): Promise<any> {
    const response = await api.get(`/api/trace/${taskId}`);
    return response.data.trace;
  },

  async getSuggestions(): Promise<string[]> {
    const response = await api.get('/api/suggest');
    return response.data.suggestions;
  },

  // Health check
  async healthCheck(): Promise<any> {
    const response = await api.get('/api/health');
    return response.data;
  },
};

export default api;

