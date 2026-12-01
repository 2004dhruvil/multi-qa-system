import React, { useState, useEffect } from 'react';
import { Trophy, BookOpen, ChevronRight, CheckCircle, XCircle, RotateCcw, ArrowLeft, Loader2, FileText, Printer } from 'lucide-react';
import { quiz as quizApi } from '../services/api';
import toast from 'react-hot-toast';

import { documents as docsApi } from '../services/api';

const QuizList = ({ onStart }) => {
  const [quizzes, setQuizzes] = useState([]);
  const [docs, setDocs] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isGenerating, setIsGenerating] = useState(false);
  const [selectedDoc, setSelectedDoc] = useState('');
  const [numQuestions, setNumQuestions] = useState(5);
  const [difficulty, setDifficulty] = useState('Medium');
  const [topic, setTopic] = useState('');

  const fetchQuizzes = async () => {
    try {
      const res = await quizApi.getAll();
      setQuizzes(res.data);
    } catch (err) {
      toast.error('Failed to load quizzes');
    }
  };

  const fetchDocs = async () => {
    try {
      const res = await docsApi.getDocuments();
      setDocs(res.data.documents || []);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    Promise.all([fetchQuizzes(), fetchDocs()]).finally(() => setIsLoading(false));
  }, []);

  const handleGenerate = async () => {
    if (!selectedDoc) {
      toast.error("Please select a document");
      return;
    }
    setIsGenerating(true);
    toast.loading("Generating quiz... this may take a moment", { id: 'quiz-gen' });
    try {
      await quizApi.generate(selectedDoc, numQuestions, difficulty, topic);
      toast.success("Quiz generated successfully!", { id: 'quiz-gen' });
      fetchQuizzes();
    } catch (err) {
      toast.error("Failed to generate quiz. The AI might be busy.", { id: 'quiz-gen' });
    } finally {
      setIsGenerating(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex justify-center items-center py-32">
        <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
      </div>
    );
  }

  return (
    <div className="p-8 max-w-4xl mx-auto animate-fade-in">
      <div className="mb-10">
        <h1 className="text-3xl font-bold text-white mb-2 flex items-center gap-3">
          <Trophy className="w-8 h-8 text-yellow-400" />
          Document Quizzes
        </h1>
        <p className="text-slate-400">Generate on-demand quizzes to test your knowledge.</p>
      </div>

      <div className="glass p-6 rounded-2xl border border-slate-700/50 mb-10">
        <h2 className="text-lg font-semibold text-white mb-4">Generate New Quiz</h2>
        <div className="flex flex-col gap-4">
          <div className="flex flex-col sm:flex-row gap-4 items-end">
            <div className="flex-1 w-full">
              <label className="block text-sm font-medium text-slate-400 mb-1">Select Document</label>
              <select
                value={selectedDoc}
                onChange={(e) => setSelectedDoc(e.target.value)}
                className="w-full px-4 py-2 bg-slate-800/50 border border-slate-700 rounded-lg text-white outline-none focus:border-indigo-500 transition-colors"
              >
                <option value="">-- Choose a document --</option>
                {docs.map(d => (
                  <option key={d.id} value={d.id}>{d.filename}</option>
                ))}
              </select>
            </div>
            <div className="w-full sm:w-32">
              <label className="block text-sm font-medium text-slate-400 mb-1">Difficulty</label>
              <select
                value={difficulty}
                onChange={(e) => setDifficulty(e.target.value)}
                className="w-full px-4 py-2 bg-slate-800/50 border border-slate-700 rounded-lg text-white outline-none focus:border-indigo-500 transition-colors"
              >
                <option value="Easy">Easy</option>
                <option value="Medium">Medium</option>
                <option value="Hard">Hard</option>
                <option value="Expert">Expert</option>
              </select>
            </div>
            <div className="w-full sm:w-32">
              <label className="block text-sm font-medium text-slate-400 mb-1">Questions</label>
              <select
                value={numQuestions}
                onChange={(e) => setNumQuestions(Number(e.target.value))}
                className="w-full px-4 py-2 bg-slate-800/50 border border-slate-700 rounded-lg text-white outline-none focus:border-indigo-500 transition-colors"
              >
                <option value={3}>3</option>
                <option value={5}>5</option>
                <option value={10}>10</option>
                <option value={15}>15</option>
              </select>
            </div>
          </div>
          <div className="flex flex-col sm:flex-row gap-4 items-end">
            <div className="flex-1 w-full">
              <label className="block text-sm font-medium text-slate-400 mb-1">Topic Focus (Optional)</label>
              <input
                type="text"
                placeholder="e.g., 'Photosynthesis' or 'Machine Learning'"
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                className="w-full px-4 py-2 bg-slate-800/50 border border-slate-700 rounded-lg text-white outline-none focus:border-indigo-500 transition-colors"
              />
            </div>
            <button
              onClick={handleGenerate}
              disabled={isGenerating || !selectedDoc}
              className="w-full sm:w-48 px-6 py-2.5 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-colors flex justify-center items-center gap-2"
            >
              {isGenerating && <Loader2 className="w-4 h-4 animate-spin" />}
              {isGenerating ? 'Generating...' : 'Generate Quiz'}
            </button>
          </div>
        </div>
      </div>

      <h2 className="text-xl font-semibold text-slate-300 mb-4">Your Quizzes</h2>
      {quizzes.length === 0 ? (
        <div className="glass rounded-2xl p-16 text-center border border-slate-800">
          <BookOpen className="w-14 h-14 text-slate-600 mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-slate-300 mb-2">No quizzes yet</h2>
          <p className="text-slate-500">Select a document above and generate your first quiz!</p>
        </div>
      ) : (
        <div className="space-y-4">
          {quizzes.map((q) => (
            <button
              key={q.id}
              onClick={() => onStart(q.document_id)}
              className="group w-full glass p-6 rounded-2xl text-left hover:bg-slate-800/40 border border-slate-700/50 hover:border-indigo-500/40 transition-all"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="p-3 bg-yellow-500/10 rounded-xl">
                    <Trophy className="w-6 h-6 text-yellow-400" />
                  </div>
                  <div>
                    <div className="flex items-center gap-2 mb-1">
                      <FileText className="w-4 h-4 text-slate-400" />
                      <h3 className="font-semibold text-white text-lg group-hover:text-indigo-300 transition-colors">
                        {q.filename}
                      </h3>
                    </div>
                    <p className="text-sm text-slate-400">{q.question_count} questions · Generated {new Date(q.created_at).toLocaleDateString()}</p>
                  </div>
                </div>
                <ChevronRight className="w-5 h-5 text-slate-500 group-hover:text-indigo-400 transition-colors" />
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
};

// ─── Quiz Taking Screen ──────────────────────────────────────────────────────
const QuizTaker = ({ documentId, onBack }) => {
  const [quiz, setQuiz] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [answered, setAnswered] = useState(false);
  const [userAnswers, setUserAnswers] = useState([]);
  const [finished, setFinished] = useState(false);
  const [reviewMode, setReviewMode] = useState(false);

  useEffect(() => {
    const fetchQuiz = async () => {
      try {
        const res = await quizApi.getByDocumentId(documentId);
        setQuiz(res.data);
      } catch (err) {
        toast.error('Failed to load quiz');
        onBack();
      } finally {
        setIsLoading(false);
      }
    };
    fetchQuiz();
  }, [documentId]);

  if (isLoading) {
    return (
      <div className="flex justify-center items-center py-32">
        <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
      </div>
    );
  }
  if (!quiz) return null;

  const questions = quiz.questions;
  const currentQ = questions[currentIdx];
  const score = userAnswers.filter((a, i) => a === questions[i].correct_answer).length;

  const handleSelect = (letter) => {
    if (answered) return;
    setSelectedAnswer(letter);
    setAnswered(true);
    setUserAnswers(prev => [...prev, letter]);
  };

  const handleNext = () => {
    if (currentIdx + 1 >= questions.length) {
      setFinished(true);
    } else {
      setCurrentIdx(i => i + 1);
      setSelectedAnswer(null);
      setAnswered(false);
    }
  };

  const handleRestart = () => {
    setCurrentIdx(0);
    setSelectedAnswer(null);
    setAnswered(false);
    setUserAnswers([]);
    setFinished(false);
    setReviewMode(false);
  };

  const getOptionLetter = (option) => option.charAt(0); // "A) ..." → "A"

  const printWorksheet = () => {
    const printContent = `
      <html>
        <head>
          <title>${quiz.filename} - Quiz Worksheet</title>
          <style>
            body { font-family: Arial, sans-serif; padding: 40px; color: #000; line-height: 1.6; }
            h1 { text-align: center; color: #333; }
            .header { display: flex; justify-content: space-between; margin-bottom: 30px; border-bottom: 2px solid #ccc; padding-bottom: 10px; }
            .question { margin-bottom: 25px; page-break-inside: avoid; }
            .options { margin-left: 20px; }
            .option { margin-bottom: 8px; }
            .page-break { page-break-before: always; }
            .answer-key { margin-top: 40px; border-top: 2px solid #ccc; padding-top: 20px; }
          </style>
        </head>
        <body>
          <h1>Quiz Worksheet</h1>
          <div class="header">
            <span><strong>Document:</strong> ${quiz.filename}</span>
            <span><strong>Name:</strong> ______________________ &nbsp;&nbsp;&nbsp; <strong>Date:</strong> _______________</span>
          </div>
          ${quiz.questions.map((q, i) => `
            <div class="question">
              <p><strong>${i + 1}. ${q.question}</strong></p>
              <div class="options">
                ${q.options.map(opt => `<div class="option">${opt}</div>`).join('')}
              </div>
            </div>
          `).join('')}
          <div class="page-break"></div>
          <div class="answer-key">
            <h2>Answer Key & Explanations</h2>
            ${quiz.questions.map((q, i) => `
              <p><strong>${i + 1}.</strong> ${q.correct_answer} <br/> <em>${q.explanation}</em></p>
            `).join('')}
          </div>
        </body>
      </html>
    `;
    const printWindow = window.open('', '_blank');
    printWindow.document.write(printContent);
    printWindow.document.close();
    printWindow.focus();
    setTimeout(() => {
      printWindow.print();
      printWindow.close();
    }, 250);
  };

  // ─── Score Screen ──────────────────────────────────────────────────────────
  if (finished && !reviewMode) {
    const pct = Math.round((score / questions.length) * 100);
    const emoji = pct === 100 ? '🏆' : pct >= 60 ? '🎉' : '📖';
    const msg = pct === 100 ? 'Perfect Score!' : pct >= 60 ? 'Well done!' : 'Keep studying!';

    return (
      <div className="p-8 max-w-2xl mx-auto animate-fade-in">
        <button onClick={onBack} className="flex items-center gap-2 text-slate-400 hover:text-white mb-8 transition-colors">
          <ArrowLeft className="w-4 h-4" /> Back to quizzes
        </button>
        <div className="glass rounded-2xl p-12 text-center border border-slate-700/50">
          <div className="text-6xl mb-4">{emoji}</div>
          <h2 className="text-3xl font-bold text-white mb-2">{msg}</h2>
          <p className="text-slate-400 mb-8">{quiz.filename}</p>

          <div className="flex items-center justify-center gap-4 mb-10">
            <div className="text-center">
              <p className="text-6xl font-black bg-gradient-to-r from-indigo-400 to-purple-400 bg-clip-text text-transparent">
                {score}/{questions.length}
              </p>
              <p className="text-slate-400 mt-1">Correct answers</p>
            </div>
          </div>

          {/* Mini result bar */}
          <div className="flex gap-2 justify-center mb-10">
            {questions.map((q, i) => (
              <div
                key={i}
                className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${
                  userAnswers[i] === q.correct_answer
                    ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/40'
                    : 'bg-red-500/20 text-red-400 border border-red-500/40'
                }`}
              >
                {i + 1}
              </div>
            ))}
          </div>

          <div className="flex gap-4 justify-center">
            <button
              onClick={printWorksheet}
              className="flex items-center gap-2 px-6 py-3 glass text-slate-300 border border-slate-600 rounded-xl hover:bg-slate-800 transition-all"
            >
              <Printer className="w-4 h-4" /> Export PDF
            </button>
            <button
              onClick={() => setReviewMode(true)}
              className="flex items-center gap-2 px-6 py-3 glass text-indigo-400 border border-indigo-500/30 rounded-xl hover:bg-indigo-600/10 transition-all"
            >
              <BookOpen className="w-4 h-4" /> Review Answers
            </button>
            <button
              onClick={handleRestart}
              className="flex items-center gap-2 px-6 py-3 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl transition-all"
            >
              <RotateCcw className="w-4 h-4" /> Try Again
            </button>
          </div>
        </div>
      </div>
    );
  }

  // ─── Review Mode ───────────────────────────────────────────────────────────
  if (reviewMode) {
    return (
      <div className="p-8 max-w-3xl mx-auto animate-fade-in">
        <button onClick={() => setReviewMode(false)} className="flex items-center gap-2 text-slate-400 hover:text-white mb-8 transition-colors">
          <ArrowLeft className="w-4 h-4" /> Back to score
        </button>
        <h2 className="text-2xl font-bold text-white mb-6">Answer Review — {quiz.filename}</h2>
        <div className="space-y-6">
          {questions.map((q, qi) => {
            const userAns = userAnswers[qi];
            const isCorrect = userAns === q.correct_answer;
            return (
              <div key={qi} className={`glass p-6 rounded-2xl border ${isCorrect ? 'border-emerald-500/30' : 'border-red-500/30'}`}>
                <div className="flex items-start gap-3 mb-4">
                  {isCorrect
                    ? <CheckCircle className="w-5 h-5 text-emerald-400 mt-0.5 shrink-0" />
                    : <XCircle className="w-5 h-5 text-red-400 mt-0.5 shrink-0" />
                  }
                  <p className="font-semibold text-white">Q{qi + 1}: {q.question}</p>
                </div>
                <div className="space-y-2 mb-4 pl-8">
                  {q.options.map((opt) => {
                    const letter = getOptionLetter(opt);
                    const isCorrectOpt = letter === q.correct_answer;
                    const isUserOpt = letter === userAns;
                    return (
                      <div
                        key={letter}
                        className={`px-4 py-2 rounded-lg text-sm ${
                          isCorrectOpt
                            ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40'
                            : isUserOpt && !isCorrect
                            ? 'bg-red-500/20 text-red-300 border border-red-500/40'
                            : 'text-slate-400'
                        }`}
                      >
                        {opt} {isCorrectOpt && '✓'} {isUserOpt && !isCorrect && '✗'}
                      </div>
                    );
                  })}
                </div>
                <p className="pl-8 text-sm text-slate-400 italic">💡 {q.explanation}</p>
              </div>
            );
          })}
        </div>
        <button onClick={handleRestart} className="mt-8 flex items-center gap-2 px-6 py-3 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl transition-all">
          <RotateCcw className="w-4 h-4" /> Retake Quiz
        </button>
      </div>
    );
  }

  // ─── Question Screen ───────────────────────────────────────────────────────
  return (
    <div className="p-8 max-w-2xl mx-auto animate-fade-in">
      <div className="flex justify-between items-center mb-6">
        <button onClick={onBack} className="flex items-center gap-2 text-slate-400 hover:text-white transition-colors">
          <ArrowLeft className="w-4 h-4" /> Back to quizzes
        </button>
        <button onClick={printWorksheet} className="flex items-center gap-2 text-indigo-400 hover:text-indigo-300 transition-colors">
          <Printer className="w-4 h-4" /> Export as PDF
        </button>
      </div>

      {/* Progress bar */}
      <div className="mb-6">
        <div className="flex justify-between text-sm text-slate-400 mb-2">
          <span>{quiz.filename}</span>
          <span>Question {currentIdx + 1} of {questions.length}</span>
        </div>
        <div className="w-full bg-slate-800 rounded-full h-2">
          <div
            className="bg-gradient-to-r from-indigo-500 to-purple-500 h-2 rounded-full transition-all duration-500"
            style={{ width: `${((currentIdx + 1) / questions.length) * 100}%` }}
          />
        </div>
      </div>

      {/* Question Card */}
      <div className="glass rounded-2xl p-8 border border-slate-700/50">
        <h2 className="text-xl font-semibold text-white mb-8 leading-relaxed">
          {currentQ.question}
        </h2>

        <div className="space-y-3">
          {currentQ.options.map((opt) => {
            const letter = getOptionLetter(opt);
            const isSelected = selectedAnswer === letter;
            const isCorrect = letter === currentQ.correct_answer;

            let style = 'bg-slate-800/50 border-slate-700 text-slate-300 hover:bg-slate-700/50 hover:border-indigo-500/50';
            if (answered) {
              if (isCorrect) style = 'bg-emerald-500/20 border-emerald-500 text-emerald-300';
              else if (isSelected) style = 'bg-red-500/20 border-red-500 text-red-300';
              else style = 'bg-slate-800/30 border-slate-700/50 text-slate-500';
            } else if (isSelected) {
              style = 'bg-indigo-500/20 border-indigo-500 text-indigo-300';
            }

            return (
              <button
                key={letter}
                onClick={() => handleSelect(letter)}
                disabled={answered}
                className={`w-full text-left px-5 py-4 rounded-xl border transition-all duration-200 font-medium ${style}`}
              >
                {opt}
              </button>
            );
          })}
        </div>

        {/* Explanation */}
        {answered && (
          <div className={`mt-6 p-4 rounded-xl border text-sm ${
            selectedAnswer === currentQ.correct_answer
              ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-300'
              : 'bg-red-500/10 border-red-500/30 text-red-300'
          }`}>
            <span className="font-semibold">
              {selectedAnswer === currentQ.correct_answer ? '✅ Correct! ' : `❌ Incorrect. The answer is ${currentQ.correct_answer}. `}
            </span>
            {currentQ.explanation}
          </div>
        )}

        {answered && (
          <button
            onClick={handleNext}
            className="mt-6 w-full py-3 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white font-semibold rounded-xl transition-all"
          >
            {currentIdx + 1 >= questions.length ? 'See Results 🏆' : 'Next Question →'}
          </button>
        )}
      </div>
    </div>
  );
};

// ─── Main Quiz Page ──────────────────────────────────────────────────────────
const Quiz = () => {
  const [activeDocumentId, setActiveDocumentId] = useState(null);

  return (
    <div className="min-h-full animate-fade-in">
      {activeDocumentId ? (
        <QuizTaker documentId={activeDocumentId} onBack={() => setActiveDocumentId(null)} />
      ) : (
        <QuizList onStart={setActiveDocumentId} />
      )}
    </div>
  );
};

export default Quiz;
