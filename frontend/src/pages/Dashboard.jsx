import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FileText, MessageSquare, Brain, Upload, ArrowRight } from 'lucide-react';
import { documents, chat } from '../services/api';

const Dashboard = () => {
  const [stats, setStats] = useState({ docs: 0, chats: 0 });
  const [recentDocs, setRecentDocs] = useState([]);
  const [recentChats, setRecentChats] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [docsRes, chatsRes] = await Promise.all([
          documents.getDocuments().catch(() => ({ data: [] })),
          chat.getChatHistory().catch(() => ({ data: [] }))
        ]);
        const docs = docsRes.data?.documents || [];
        const chats = chatsRes.data || [];
        setStats({ docs: docs.length, chats: chats.length });
        setRecentDocs(docs.slice(0, 5));
        setRecentChats(chats.slice(0, 3));
      } catch (err) {
        console.error("Error fetching dashboard data", err);
      }
    };
    fetchData();
  }, []);

  return (
    <div className="p-8 max-w-6xl mx-auto animate-fade-in">
      <div className="mb-10">
        <h1 className="text-4xl font-extrabold bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 bg-clip-text text-transparent mb-2">
          Your AI Research Assistant
        </h1>
        <p className="text-slate-400">Ask questions across all your uploaded documents instantly.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-10">
        <StatCard icon={FileText} label="Total Documents" value={stats.docs} color="text-blue-400" bg="bg-blue-500/10" />
        <StatCard icon={MessageSquare} label="Conversations" value={stats.chats} color="text-indigo-400" bg="bg-indigo-500/10" />
        <StatCard icon={Brain} label="Questions Asked" value="-" color="text-purple-400" bg="bg-purple-500/10" />
        <StatCard icon={Upload} label="Latest Upload" value={recentDocs.length > 0 ? new Date(recentDocs[0].uploaded_at).toLocaleDateString() : 'N/A'} color="text-emerald-400" bg="bg-emerald-500/10" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold">Recent Documents</h2>
            <Link to="/documents" className="text-sm text-indigo-400 hover:text-indigo-300 flex items-center gap-1">
              View All <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          <div className="glass rounded-xl overflow-hidden">
            {recentDocs.length === 0 ? (
              <div className="p-8 text-center text-slate-500">No documents uploaded yet</div>
            ) : (
              <div className="divide-y divide-slate-800/50">
                {recentDocs.map(doc => (
                  <div key={doc.id} className="p-4 flex items-center justify-between hover:bg-slate-800/30 transition-colors">
                    <div className="flex items-center gap-3">
                      <FileText className="w-5 h-5 text-blue-400" />
                      <span className="font-medium text-slate-200">{doc.filename}</span>
                    </div>
                    <span className="text-sm text-slate-500">{new Date(doc.uploaded_at).toLocaleDateString()}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold">Recent Chats</h2>
          </div>
          <div className="space-y-4">
            {recentChats.length === 0 ? (
              <div className="glass p-6 rounded-xl text-center text-slate-500">No chat history</div>
            ) : (
              recentChats.map(c => (
                <Link key={c.id} to={`/chat/${c.id}`} className="block glass p-4 rounded-xl hover:bg-slate-800/50 transition-colors border border-transparent hover:border-indigo-500/30">
                  <h3 className="font-medium text-slate-200 truncate">{c.title || 'New Conversation'}</h3>
                  <p className="text-xs text-slate-500 mt-2">{new Date(c.created_at).toLocaleDateString()}</p>
                </Link>
              ))
            )}
            <Link to="/chat" className="flex items-center justify-center gap-2 w-full py-3 bg-indigo-600/20 text-indigo-400 rounded-xl hover:bg-indigo-600/30 transition-colors border border-indigo-500/30">
              <MessageSquare className="w-4 h-4" />
              <span>Start New Chat</span>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

const StatCard = ({ icon: Icon, label, value, color, bg }) => (
  <div className="glass p-6 rounded-2xl flex items-center gap-4">
    <div className={`p-3 rounded-xl ${bg}`}>
      <Icon className={`w-6 h-6 ${color}`} />
    </div>
    <div>
      <p className="text-sm text-slate-400">{label}</p>
      <p className="text-2xl font-bold text-white mt-1">{value}</p>
    </div>
  </div>
);

export default Dashboard;
