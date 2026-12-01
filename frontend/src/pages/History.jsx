import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { History as HistoryIcon, MessageSquare, Trash2, ChevronRight, Clock } from 'lucide-react';
import { chat as chatApi } from '../services/api';
import toast from 'react-hot-toast';

const History = () => {
  const [conversations, setConversations] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  const fetchHistory = async () => {
    setIsLoading(true);
    try {
      const res = await chatApi.getChatHistory();
      setConversations(res.data);
    } catch (err) {
      toast.error('Failed to load history');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const handleDelete = async (id, e) => {
    e.preventDefault();
    e.stopPropagation();
    if (!window.confirm('Delete this conversation?')) return;
    
    try {
      await chatApi.deleteConversation(id);
      setConversations(conversations.filter(c => c.id !== id));
      toast.success('Conversation deleted');
    } catch (err) {
      toast.error('Failed to delete');
    }
  };

  return (
    <div className="p-8 max-w-5xl mx-auto animate-fade-in">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2 flex items-center gap-3">
          <HistoryIcon className="w-8 h-8 text-indigo-400" />
          Chat History
        </h1>
        <p className="text-slate-400">Review your past conversations and generated insights.</p>
      </div>

      {isLoading ? (
        <div className="text-center py-20 text-slate-500">Loading history...</div>
      ) : conversations.length === 0 ? (
        <div className="glass rounded-xl p-16 text-center border border-slate-800">
          <MessageSquare className="w-12 h-12 text-slate-600 mx-auto mb-4" />
          <h2 className="text-xl font-medium text-slate-300">No history found</h2>
          <p className="text-slate-500 mt-2">Start a new chat to begin exploring your documents.</p>
          <Link to="/chat" className="inline-block mt-6 px-6 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg transition-colors">
            New Chat
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {conversations.map(conv => (
            <Link 
              key={conv.id} 
              to={`/chat/${conv.id}`}
              className="group block glass p-5 rounded-xl hover:bg-slate-800/40 border border-slate-700/50 hover:border-indigo-500/30 transition-all"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-start gap-4">
                  <div className="p-3 bg-indigo-500/10 rounded-lg text-indigo-400 mt-1">
                    <MessageSquare className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="text-lg font-medium text-slate-200 group-hover:text-indigo-300 transition-colors">
                      {conv.title || 'New Conversation'}
                    </h3>
                    <div className="flex items-center gap-4 mt-2 text-xs text-slate-500">
                      <span className="flex items-center gap-1">
                        <Clock className="w-3.5 h-3.5" />
                        {new Date(conv.created_at).toLocaleString()}
                      </span>
                    </div>
                  </div>
                </div>
                
                <div className="flex items-center gap-4">
                  <button 
                    onClick={(e) => handleDelete(conv.id, e)}
                    className="p-2 text-slate-500 hover:text-red-400 hover:bg-red-500/10 rounded-lg opacity-0 group-hover:opacity-100 transition-all"
                  >
                    <Trash2 className="w-5 h-5" />
                  </button>
                  <ChevronRight className="w-5 h-5 text-slate-600 group-hover:text-indigo-400 transition-colors" />
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
};

export default History;
