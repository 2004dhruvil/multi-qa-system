import React from 'react';
import { FileText, Bookmark } from 'lucide-react';

const SourceReference = ({ source }) => {
  return (
    <div className="inline-flex items-center gap-2 bg-slate-800/60 border border-slate-700/50 rounded-md px-3 py-1.5 text-xs mr-2 mb-2 hover:bg-slate-700/60 transition-colors group">
      <FileText className="w-3.5 h-3.5 text-indigo-400" />
      <span className="text-slate-300 font-medium truncate max-w-[150px]" title={source.filename}>
        {source.filename}
      </span>
      {source.page_number && (
        <span className="flex items-center gap-1 bg-indigo-500/20 text-indigo-300 px-1.5 py-0.5 rounded text-[10px]">
          <Bookmark className="w-3 h-3" />
          pg. {source.page_number}
        </span>
      )}
    </div>
  );
};

export default SourceReference;
