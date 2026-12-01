import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { MessageSquarePlus, MessageSquare, ChevronRight } from 'lucide-react';
import ChatWindow from '../components/ChatWindow';
import { chat as chatApi } from '../services/api';
import toast from 'react-hot-toast';

const Chat = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [conversations, setConversations] = useState([]);
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isSending, setIsSending] = useState(false);

  useEffect(() => {
    fetchHistory();
  }, []);

  useEffect(() => {
    if (id) {
      fetchConversation(id);
    } else {
      setMessages([]);
    }
  }, [id]);

  const fetchHistory = async () => {
    try {
      const res = await chatApi.getChatHistory();
      setConversations(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchConversation = async (convId) => {
    setIsLoading(true);
    try {
      const res = await chatApi.getConversation(convId);
      // Backend returns { conversation: {...}, messages: [...] }
      const msgs = res.data.messages || [];
      const formattedMsgs = msgs.flatMap(m => [
        { role: 'user', content: m.question },
        { role: 'assistant', content: m.answer, sources: m.sources }
      ]);
      setMessages(formattedMsgs);
    } catch (err) {
      toast.error('Failed to load conversation');
      navigate('/chat');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendMessage = async (text) => {
    // Add optimistic user message
    setMessages(prev => [...prev, { role: 'user', content: text }]);
    setIsSending(true);

    try {
      const res = await chatApi.sendQuery(text, id);
      
      // If it's a new conversation, the backend will return a conversation_id
      if (!id && res.data.conversation_id) {
        // We navigate to the new ID, which will re-fetch history and the conversation
        navigate(`/chat/${res.data.conversation_id}`);
      } else {
        // Just append the bot's response
        setMessages(prev => [...prev, { 
          role: 'assistant', 
          content: res.data.answer,
          sources: res.data.sources 
        }]);
      }
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to get response');
      // Remove the optimistic user message on error
      setMessages(prev => prev.slice(0, -1));
    } finally {
      setIsSending(false);
    }
  };

  return (
    <div className="flex h-full animate-fade-in">
      {/* Sidebar for conversations */}
      <div className="w-72 border-r border-slate-800 bg-surface-900/50 flex flex-col hidden md:flex">
        <div className="p-4 border-b border-slate-800">
          <button
            onClick={() => navigate('/chat')}
            className="w-full flex items-center justify-center gap-2 py-2.5 bg-indigo-600/20 text-indigo-400 rounded-lg hover:bg-indigo-600/30 transition-colors border border-indigo-500/30"
          >
            <MessageSquarePlus className="w-4 h-4" />
            <span className="font-medium">New Chat</span>
          </button>
        </div>
        
        <div className="flex-1 overflow-y-auto p-3 space-y-1">
          <p className="text-xs font-semibold text-slate-500 px-3 py-2 uppercase tracking-wider">Recent</p>
          {conversations.map(c => (
            <button
              key={c.id}
              onClick={() => navigate(`/chat/${c.id}`)}
              className={`w-full flex items-center justify-between p-3 rounded-lg text-left transition-colors ${
                id === c.id ? 'bg-indigo-500/10 text-indigo-300' : 'text-slate-400 hover:bg-slate-800/50 hover:text-slate-200'
              }`}
            >
              <div className="flex items-center gap-3 overflow-hidden">
                <MessageSquare className="w-4 h-4 shrink-0" />
                <span className="truncate text-sm">{c.title || 'New Conversation'}</span>
              </div>
              {id === c.id && <ChevronRight className="w-4 h-4 shrink-0" />}
            </button>
          ))}
        </div>
      </div>

      {/* Main chat area */}
      <div className="flex-1 flex flex-col min-w-0 bg-surface-950 relative">
        <ChatWindow 
          messages={messages} 
          onSendMessage={handleSendMessage} 
          isLoading={isSending || isLoading} 
        />
      </div>
    </div>
  );
};

export default Chat;
