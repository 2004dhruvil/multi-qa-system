import React from 'react';
import { FileText, Trash2, Calendar, HardDrive, RefreshCw } from 'lucide-react';

const DocumentCard = ({ doc, onDelete }) => {
  const getStatusColor = (status) => {
    switch(status) {
      case 'processed': return 'text-emerald-400 bg-emerald-400/10 border-emerald-400/20';
      case 'failed': return 'text-red-400 bg-red-400/10 border-red-400/20';
      default: return 'text-yellow-400 bg-yellow-400/10 border-yellow-400/20';
    }
  };

  return (
    <div className="glass p-5 rounded-xl border border-slate-700/50 hover:border-indigo-500/30 transition-all duration-200 group flex flex-col h-full animate-fade-in">
      <div className="flex items-start justify-between mb-4">
        <div className="p-3 bg-blue-500/10 rounded-lg text-blue-400">
          <FileText className="w-6 h-6" />
        </div>
        <span className={`text-xs px-2.5 py-1 rounded-full border capitalize flex items-center gap-1.5 ${getStatusColor(doc.status)}`}>
          {doc.status === 'processing' && <RefreshCw className="w-3 h-3 animate-spin" />}
          {doc.status}
        </span>
      </div>
      
      <h3 className="font-medium text-slate-200 mb-1 truncate" title={doc.filename}>{doc.filename}</h3>
      
      <div className="mt-auto pt-4 space-y-2">
        <div className="flex items-center gap-2 text-xs text-slate-400">
          <HardDrive className="w-3.5 h-3.5" />
          <span>{(doc.file_size / 1024 / 1024).toFixed(2)} MB</span>
          <span className="mx-1">•</span>
          <span>{doc.page_count || '?'} pages</span>
        </div>
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <Calendar className="w-3.5 h-3.5" />
          <span>{new Date(doc.created_at).toLocaleDateString()}</span>
        </div>
      </div>

      <button
        onClick={() => {
          if (window.confirm('Are you sure you want to delete this document?')) {
            onDelete(doc.id);
          }
        }}
        className="absolute top-4 right-4 p-2 text-slate-500 hover:text-red-400 hover:bg-red-400/10 rounded-lg opacity-0 group-hover:opacity-100 transition-all"
        title="Delete"
      >
        <Trash2 className="w-4 h-4" />
      </button>
    </div>
  );
};

export default DocumentCard;
