import React from 'react';
import ReactMarkdown from 'react-markdown';
import { User, Brain } from 'lucide-react';
import SourceReference from './SourceReference';

const ChatMessage = ({ msg }) => {
  const isBot = msg.role === 'assistant';

  return (
    <div className={`flex gap-4 p-6 animate-slide-up ${isBot ? 'glass border-x-0 border-y border-slate-800/50' : ''}`}>
      <div className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 mt-1 ${isBot ? 'bg-indigo-500 glow-sm' : 'bg-slate-700'}`}>
        {isBot ? <Brain className="w-5 h-5 text-white" /> : <User className="w-5 h-5 text-slate-300" />}
      </div>
      
      <div className="flex-1 space-y-4 min-w-0">
        <div className="prose prose-invert prose-indigo max-w-none text-slate-300">
          <ReactMarkdown>{msg.content}</ReactMarkdown>
        </div>
        
        {isBot && msg.sources && msg.sources.length > 0 && (
          <div className="pt-4 mt-4 border-t border-slate-800/50">
            <p className="text-xs text-slate-500 font-medium mb-2 uppercase tracking-wider">Sources</p>
            <div className="flex flex-wrap">
              {msg.sources.map((src, i) => (
                <SourceReference key={i} source={src} />
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatMessage;
