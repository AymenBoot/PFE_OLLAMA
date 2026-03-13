import React, { useState, useEffect, useRef } from 'react';
import { 
  Plus, 
  FileText, 
  Send, 
  AlertTriangle, 
  ShieldCheck, 
  Activity, 
  Search, 
  Zap, 
  Clock,
  Menu,
  X,
  MessageCircle
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';

// --- Composants UI ---

const Sidebar = ({ files, onNewEmergency, currentFiles }) => (
  <aside className="w-80 bg-[#0f172a] h-screen fixed left-0 top-0 text-slate-300 flex flex-col p-6 z-50">
    <div className="flex items-center gap-3 mb-10">
      <div className="bg-blue-600 p-2 rounded-lg">
        <Activity className="text-white w-6 h-6" />
      </div>
      <h1 className="text-xl font-bold text-white tracking-tight">Assistance Médicale</h1>
    </div>

    <button 
      onClick={onNewEmergency}
      className="flex items-center justify-center gap-2 w-full py-3 px-4 rounded-xl bg-gradient-to-r from-blue-700 to-blue-600 text-white font-semibold shadow-lg shadow-blue-900/20 hover:from-blue-600 hover:to-blue-500 transition-all mb-10 group"
    >
      <Plus className="w-5 h-5 group-hover:rotate-90 transition-transform" />
      Nouvelle Urgence
    </button>

    <div className="flex-1 overflow-y-auto custom-scrollbar">
      <h2 className="text-xs font-semibold text-slate-500 uppercase tracking-widest mb-4 flex items-center gap-2">
        <FileText className="w-4 h-4" />
        Bibliothèque de Documents
      </h2>
      <div className="space-y-3">
        {files.map((file, idx) => (
          <div key={idx} className="bg-slate-800/40 border border-slate-700/50 p-3 rounded-xl hover:bg-slate-700/40 transition-colors cursor-default group">
            <div className="flex items-center gap-3">
              <div className="bg-slate-700 p-1.5 rounded-lg group-hover:bg-blue-900/30 transition-colors">
                <FileText className="w-4 h-4 text-blue-400" />
              </div>
              <span className="text-sm font-medium truncate">{file}</span>
            </div>
          </div>
        ))}
        {files.length === 0 && <p className="text-xs text-slate-600 italic">Aucun document indexé.</p>}
      </div>
    </div>

    <div className="mt-auto pt-6 border-t border-slate-800">
      <div className="bg-slate-800/50 border border-slate-700/50 rounded-xl p-3 flex items-center gap-3">
        <div className="bg-green-500/10 p-1.5 rounded-full">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
        </div>
        <div className="flex flex-col">
          <span className="text-[10px] text-slate-500 uppercase font-bold tracking-tighter">Mode : 100% Local</span>
          <span className="text-xs font-semibold text-white">Moteur Ollama (Llama 3)</span>
        </div>
      </div>
    </div>
  </aside>
);

const Message = ({ msg }) => {
  const isUser = msg.role === 'user';
  
  return (
    <motion.div 
      initial={{ opacity: 0, y: 10, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.3 }}
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-6`}
    >
      <div className={`max-w-[80%] ${isUser ? 'order-1' : 'order-1'}`}>
        {!isUser && msg.is_emergency && (
          <div className="flex items-center gap-2 mb-2 text-red-600 font-bold text-xs uppercase tracking-widest px-1">
            <AlertTriangle className="w-4 h-4" />
            Action Prioritaire
          </div>
        )}
        
        <div className={`
          p-5 rounded-2xl shadow-sm border
          ${isUser 
            ? 'bg-[#0056b3] text-white border-blue-700 rounded-tr-none' 
            : `bg-white text-slate-800 border-slate-100 rounded-tl-none 
               ${msg.is_emergency ? 'ring-2 ring-red-500/20 border-red-100 animate-pulse-subtle' : ''}`
          }
        `}>
          {msg.is_emergency && !isUser && (
            <div className="bg-red-50 border border-red-100 rounded-lg p-3 mb-4 text-red-800 text-sm font-semibold flex gap-3">
              <span className="text-xl">⚠️</span>
              <p>SITUATION CRITIQUE DÉTECTÉE : Veuillez contacter immédiatement le 15 ou le 112.</p>
            </div>
          )}
          
          <p className="text-[15px] leading-relaxed whitespace-pre-wrap">{msg.content}</p>

          {!isUser && msg.metrics && (
            <div className="mt-4 pt-3 border-t border-slate-100 flex flex-wrap gap-4 text-[10px] text-slate-400 font-medium tracking-tight">
              <span className="flex items-center gap-1.5 bg-slate-50 px-2 py-1 rounded-full border border-slate-100">
                <Clock className="w-3 h-3" /> {msg.metrics.total_time}s
              </span>
              <span className="flex items-center gap-1.5 bg-slate-50 px-2 py-1 rounded-full border border-slate-100">
                <Search className="w-3 h-3" /> Retrieval: {msg.metrics.retrieval_time}s
              </span>
              <span className="flex items-center gap-1.5 bg-slate-50 px-2 py-1 rounded-full border border-slate-100">
                <Zap className="w-3 h-3" /> {msg.metrics.words_per_second} words/s
              </span>
            </div>
          )}
        </div>
        
        {!isUser && msg.disclaimer && (
          <p className="text-[10px] text-slate-400 mt-2 px-1 italic">{msg.disclaimer}</p>
        )}
      </div>
    </motion.div>
  );
};

const SkeletonLoader = () => (
  <div className="flex justify-start mb-6">
    <div className="bg-white border border-slate-100 p-5 rounded-2xl rounded-tl-none shadow-sm w-full max-w-[60%]">
      <div className="space-y-3">
        <div className="h-3 bg-slate-100 rounded-full w-full animate-pulse"></div>
        <div className="h-3 bg-slate-100 rounded-full w-[85%] animate-pulse"></div>
        <div className="h-3 bg-slate-100 rounded-full w-[60%] animate-pulse"></div>
      </div>
    </div>
  </div>
);

// --- Application Principale ---

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [docs, setDocs] = useState([]);
  const scrollRef = useRef(null);

  useEffect(() => {
    fetchDocs();
  }, []);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isLoading]);

  const fetchDocs = async () => {
    try {
      const res = await axios.get('http://localhost:8000/docs-list');
      setDocs(res.data.files);
    } catch (err) {
      console.error("Erreur lors de la récupération des docs", err);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMsg = { role: 'user', content: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsLoading(true);

    try {
      const res = await axios.post('http://localhost:8000/chat', { message: input });
      const aiMsg = { 
        role: 'assistant', 
        content: res.data.answer,
        metrics: res.data.metrics,
        is_emergency: res.data.is_emergency,
        disclaimer: res.data.disclaimer
      };
      setMessages(prev => [...prev, aiMsg]);
    } catch (err) {
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        content: "Une erreur système est survenue. Veuillez vérifier que le serveur backend est lancé." 
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewEmergency = () => {
    setMessages([]);
  };

  return (
    <div className="min-h-screen bg-[#f8fafc] flex font-sans selection:bg-blue-100 selection:text-blue-900">
      <Sidebar files={docs} onNewEmergency={handleNewEmergency} />

      <main className="flex-1 ml-80 flex flex-col h-screen relative">
        <header className="bg-white/80 backdrop-blur-md border-b border-slate-200/60 sticky top-0 z-40 px-8 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-3 h-3 bg-blue-600 rounded-full"></div>
            <h2 className="text-sm font-bold text-slate-800 tracking-tight flex items-center gap-2">
              Statut du Système : <span className="text-green-600">Opérationnel (Local)</span>
            </h2>
          </div>
          <div className="flex items-center gap-4 text-xs text-slate-500 font-medium">
            <span className="flex items-center gap-1.5"><ShieldCheck className="w-3.5 h-3.5 text-blue-500" /> Sécurisé par Chiffrement Local</span>
          </div>
        </header>

        <div 
          className="flex-1 overflow-y-auto px-10 py-10 custom-scrollbar scroll-smooth"
          ref={scrollRef}
        >
          {messages.length === 0 && (
            <div className="h-full flex flex-col items-center justify-center text-center max-w-xl mx-auto opacity-40">
              <MessageCircle className="w-16 h-16 text-slate-300 mb-6" />
              <h3 className="text-2xl font-bold text-slate-400 mb-4">Prêt à vous assister</h3>
              <p className="text-slate-400 text-sm leading-relaxed">
                Décrivez les symptômes ou demandez un protocole de premiers secours. 
                L'IA analyse vos documents officiels en temps réel pour une réponse précise.
              </p>
            </div>
          )}

          <AnimatePresence>
            {messages.map((msg, idx) => (
              <Message key={idx} msg={msg} />
            ))}
          </AnimatePresence>

          {isLoading && <SkeletonLoader />}
        </div>

        <div className="px-10 pb-10 pt-4 bg-gradient-to-t from-[#f8fafc] via-[#f8fafc] to-transparent">
          <form 
            onSubmit={handleSubmit}
            className="max-w-4xl mx-auto relative group"
          >
            <div className="absolute -inset-1 bg-gradient-to-r from-blue-500/10 to-transparent rounded-2xl blur opacity-0 group-focus-within:opacity-100 transition duration-500 translate-y-2"></div>
            <div className="relative flex items-center">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ex: Que faire en cas de brûlure thermique ?"
                className="w-full bg-white border border-slate-200 text-slate-800 text-sm rounded-2xl py-5 pl-8 pr-16 shadow-lg shadow-slate-200/40 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-400 transition-all placeholder:text-slate-400 font-medium"
              />
              <button 
                type="submit"
                disabled={isLoading || !input.trim()}
                className="absolute right-3 p-3 bg-[#0056b3] text-white rounded-xl hover:bg-blue-700 disabled:opacity-30 disabled:hover:bg-[#0056b3] transition-all shadow-md active:scale-95"
              >
                <Send className="w-5 h-5" />
              </button>
            </div>
          </form>
          <p className="text-center mt-4 text-[10px] text-slate-400 font-medium">
            L'assistant peut faire des erreurs. Appelez toujours les secours en cas de doute.
          </p>
        </div>
      </main>

      <style>{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 5px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: transparent;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: #e2e8f0;
          border-radius: 10px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {
          background: #cbd5e1;
        }
        @keyframes pulse-subtle {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.95; }
        }
        .animate-pulse-subtle {
          animation: pulse-subtle 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
        }
      `}</style>
    </div>
  );
}
