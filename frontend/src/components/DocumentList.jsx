import React from 'react';
import DocumentCard from './DocumentCard';
import { Inbox } from 'lucide-react';

const DocumentList = ({ documents, onDelete }) => {
  if (!documents || documents.length === 0) {
    return (
      <div className="glass rounded-xl p-12 text-center flex flex-col items-center justify-center">
        <div className="p-4 bg-slate-800/50 rounded-full mb-4">
          <Inbox className="w-8 h-8 text-slate-500" />
        </div>
        <h3 className="text-lg font-medium text-slate-300">No documents yet</h3>
        <p className="text-slate-500 mt-1 max-w-sm">Upload some PDFs above to start analyzing and chatting with your documents.</p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
      {documents.map(doc => (
        <DocumentCard key={doc.id} doc={doc} onDelete={onDelete} />
      ))}
    </div>
  );
};

export default DocumentList;
