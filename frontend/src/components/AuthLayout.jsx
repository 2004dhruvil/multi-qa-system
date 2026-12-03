import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Brain, FileText, MessageSquare, Sparkles, ShieldCheck } from 'lucide-react';

const FEATURES = [
  {
    icon: FileText,
    title: 'Strictly Document-Grounded',
    description: 'Every answer is pulled directly from your uploaded PDFs with page-level source citations.',
  },
  {
    icon: MessageSquare,
    title: 'Multi-Document Chat',
    description: 'Ask natural-language questions across multiple documents in persistent chat threads.',
  },
  {
    icon: Sparkles,
    title: 'Instant MCQ Quiz Studio',
    description: 'Generate custom difficulty and topic-focused multiple-choice quizzes from any PDF.',
  },
];

const AuthLayout = ({ title, subtitle, children }) => {
  const { pathname } = useLocation();
  const isLogin = pathname === '/login';

  return (
    <div className="min-h-screen relative overflow-hidden bg-surface-950 text-slate-100 flex items-center justify-center px-4 py-4 sm:px-6 lg:px-10">
      {/* Ambient background glows & subtle grid matching app palette */}
      <div
        className="pointer-events-none absolute inset-0 opacity-25"
        style={{
          backgroundImage:
            'linear-gradient(to right, rgba(99, 102, 241, 0.12) 1px, transparent 1px), linear-gradient(to bottom, rgba(99, 102, 241, 0.12) 1px, transparent 1px)',
          backgroundSize: '48px 48px',
          maskImage: 'radial-gradient(ellipse at center, black 40%, transparent 80%)',
          WebkitMaskImage: 'radial-gradient(ellipse at center, black 40%, transparent 80%)',
        }}
      />
      <div className="pointer-events-none absolute -top-24 -left-24 w-[28rem] h-[28rem] bg-indigo-600/20 rounded-full blur-3xl" />
      <div className="pointer-events-none absolute -bottom-24 -right-24 w-[28rem] h-[28rem] bg-purple-600/20 rounded-full blur-3xl" />
      <div className="pointer-events-none absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[36rem] h-[20rem] bg-indigo-500/10 rounded-full blur-3xl" />

      <div className="relative z-10 w-full max-w-6xl grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center">
        {/* Left brand & product showcase (desktop) */}
        <motion.div
          initial={{ opacity: 0, x: -18 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.4, ease: 'easeOut' }}
          className="hidden lg:flex lg:col-span-6 flex-col justify-between space-y-8 pr-4"
        >
          <div className="space-y-5">
            <div className="inline-flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 glow">
                <Brain className="w-7 h-7 text-white" />
              </div>
              <div>
                <div className="flex items-center gap-2.5">
                  <span className="text-xl font-bold tracking-tight text-white">DocuMind AI</span>
                  <span className="text-[11px] font-medium uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                    RAG Workspace
                  </span>
                </div>
                <p className="text-xs text-slate-400">Multi-Document QA &amp; Quiz Assistant</p>
              </div>
            </div>

            <h1 className="text-4xl xl:text-[2.75rem] font-extrabold leading-[1.15] tracking-tight text-white">
              Turn your PDFs into an{' '}
              <span className="bg-gradient-to-r from-indigo-400 via-purple-400 to-indigo-300 bg-clip-text text-transparent">
                interactive knowledge base.
              </span>
            </h1>

            <p className="text-slate-400 text-base leading-relaxed max-w-lg">
              Upload study notes, research papers, or manuals—get fast, citation-backed answers and
              AI-generated quizzes tailored to your documents.
            </p>
          </div>

          <div className="space-y-3.5">
            {FEATURES.map(({ icon: Icon, title: featTitle, description }) => (
              <div
                key={featTitle}
                className="glass-dark rounded-xl p-4 flex items-start gap-3.5 border border-indigo-500/15 hover:border-indigo-500/35 transition-colors"
              >
                <div className="p-2 rounded-lg bg-indigo-500/15 border border-indigo-500/25 text-indigo-400 shrink-0 mt-0.5">
                  <Icon className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-slate-100">{featTitle}</h3>
                  <p className="text-xs text-slate-400 mt-0.5 leading-relaxed">{description}</p>
                </div>
              </div>
            ))}
          </div>

          <div className="flex items-center justify-between pt-2 border-t border-slate-800/80 text-xs text-slate-400">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-indigo-400" />
              <span>Private per-user vector index &amp; JWT auth</span>
            </div>
            <span className="px-2.5 py-1 rounded-md bg-surface-900/90 border border-slate-800 text-indigo-300 font-medium">
              Page-cited answers
            </span>
          </div>
        </motion.div>

        {/* Right authentication card */}
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.35, ease: 'easeOut' }}
          className="lg:col-span-6 w-full max-w-md mx-auto"
        >
          {/* Compact mobile brand header */}
          <div className="flex lg:hidden items-center justify-center gap-3 mb-4">
            <div className="p-2 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 glow">
              <Brain className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="text-base font-bold text-white leading-tight">DocuMind AI</div>
              <div className="text-xs text-slate-400">Multi-Document QA System</div>
            </div>
          </div>

          <div className="glass-dark rounded-2xl overflow-hidden shadow-2xl border border-indigo-500/20">
            {/* Subtle top accent bar */}
            <div className="h-1 w-full bg-gradient-to-r from-indigo-500 via-purple-500 to-indigo-500" />

            <div className="p-5 sm:p-7">
              {/* Segmented mode switcher */}
              <div className="grid grid-cols-2 gap-1 p-1 rounded-xl bg-surface-900/90 border border-slate-800 mb-5">
                <Link
                  to="/login"
                  className={`text-center text-sm font-medium py-2 rounded-lg transition-all ${
                    isLogin
                      ? 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-sm glow-sm'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                >
                  Sign In
                </Link>
                <Link
                  to="/register"
                  className={`text-center text-sm font-medium py-2 rounded-lg transition-all ${
                    !isLogin
                      ? 'bg-gradient-to-r from-purple-600 to-indigo-600 text-white shadow-sm glow-sm'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                >
                  Create Account
                </Link>
              </div>

              <div className="mb-5">
                <h2 className="text-2xl font-bold text-white tracking-tight">{title}</h2>
                <p className="text-sm text-slate-400 mt-1">{subtitle}</p>
              </div>

              {children}
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default AuthLayout;
