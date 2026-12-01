import React, { useState, useEffect } from 'react';
import FileUpload from '../components/FileUpload';
import DocumentList from '../components/DocumentList';
import { documents as docsApi } from '../services/api';
import toast from 'react-hot-toast';
import { RefreshCw } from 'lucide-react';

const Documents = () => {
  const [docs, setDocs] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  const fetchDocs = async () => {
    setIsLoading(true);
    try {
      const res = await docsApi.getDocuments();
      setDocs(res.data.documents || []);
    } catch (err) {
      toast.error('Failed to load documents');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDocs();
  }, []);

  const handleUpload = async (files, onProgress) => {
    try {
      await docsApi.uploadDocuments(files, onProgress);
      toast.success('Documents uploaded successfully');
      fetchDocs();
    } catch (err) {
      const errorMsg = err.response?.data?.detail || 'Failed to upload document(s)';
      toast.error(errorMsg);
      throw err;
    }
  };

  const handleDelete = async (id) => {
    try {
      await docsApi.deleteDocument(id);
      setDocs(docs.filter(d => d.id !== id));
      toast.success('Document deleted');
    } catch (err) {
      toast.error('Failed to delete document');
    }
  };

  return (
    <div className="p-8 max-w-7xl mx-auto animate-fade-in">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Knowledge Base</h1>
          <p className="text-slate-400">Manage your documents for the AI to analyze.</p>
        </div>
        <button 
          onClick={fetchDocs} 
          className="p-2.5 glass text-slate-400 hover:text-white rounded-lg transition-colors"
          title="Refresh"
        >
          <RefreshCw className={`w-5 h-5 ${isLoading ? 'animate-spin' : ''}`} />
        </button>
      </div>

      <FileUpload onUpload={handleUpload} existingDocs={docs} />
      
      {isLoading ? (
        <div className="flex justify-center py-20">
          <RefreshCw className="w-8 h-8 text-indigo-500 animate-spin" />
        </div>
      ) : (
        <DocumentList documents={docs} onDelete={handleDelete} />
      )}
    </div>
  );
};

export default Documents;
