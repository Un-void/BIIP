import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { sessionService } from '@/services/sessionService';
import { Session } from '@/types';
import { Plus, Clock, CheckCircle, ChevronRight, Activity, FileText } from 'lucide-react';
import { motion } from 'framer-motion';

export const DashboardPage = () => {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchSessions();
  }, []);

  const fetchSessions = async () => {
    try {
      const data = await sessionService.list();
      setSessions(data.sessions);
    } catch (err) {
      console.error('Failed to load sessions', err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch(status) {
      case 'OPEN': return 'text-brand-400 bg-brand-400/10';
      case 'SCREENING_COMPLETE': return 'text-status-clear bg-status-clear/10';
      case 'CLOSED': return 'text-surface-400 bg-surface-800';
      default: return 'text-status-secondary bg-status-secondary/10';
    }
  };

  const containerVariants = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.1 }
    }
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 10 },
    show: { opacity: 1, y: 0, transition: { type: 'spring', stiffness: 300, damping: 24 } }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6 animate-fade-in">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">Officer Dashboard</h1>
          <p className="text-surface-400 mt-1">Overview of recent and active screening sessions.</p>
        </div>
        <button 
          onClick={() => navigate('/screening/new')}
          className="btn-primary flex items-center shadow-[0_0_15px_rgba(99,102,241,0.3)]"
        >
          <Plus className="w-5 h-5 mr-2" />
          New Screening
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card p-6 bg-gradient-to-br from-surface-900 to-surface-850">
          <div className="flex items-center justify-between">
            <h3 className="text-surface-300 font-medium">Active Sessions</h3>
            <Activity className="w-5 h-5 text-brand-400" />
          </div>
          <p className="text-3xl font-bold text-white mt-2">{sessions.filter(s => s.status !== 'CLOSED').length}</p>
        </div>
        <div className="card p-6 bg-gradient-to-br from-surface-900 to-surface-850">
          <div className="flex items-center justify-between">
            <h3 className="text-surface-300 font-medium">Completed Today</h3>
            <CheckCircle className="w-5 h-5 text-status-clear" />
          </div>
          <p className="text-3xl font-bold text-white mt-2">{sessions.filter(s => s.status === 'CLOSED').length}</p>
        </div>
        <div className="card p-6 bg-gradient-to-br from-surface-900 to-surface-850">
          <div className="flex items-center justify-between">
            <h3 className="text-surface-300 font-medium">Avg Screening Time</h3>
            <Clock className="w-5 h-5 text-status-secondary" />
          </div>
          <p className="text-3xl font-bold text-white mt-2">2m 45s</p>
        </div>
      </div>

      <div className="card">
        <div className="px-6 py-4 border-b border-surface-800">
          <h2 className="text-lg font-semibold text-white">Recent Sessions</h2>
        </div>
        <motion.div 
          variants={containerVariants as any}
          initial="hidden"
          animate="show"
          className="divide-y divide-surface-800"
        >
          {loading ? (
            <div className="p-8 text-center text-surface-400">Loading sessions...</div>
          ) : sessions.length === 0 ? (
            <div className="p-8 text-center text-surface-400">No sessions found. Start a new screening.</div>
          ) : (
            sessions.map(session => {
              const isClosed = session.status === 'CLOSED';
              return (
                <motion.div 
                  variants={itemVariants as any}
                  key={session.id} 
                  className={`px-6 py-4 flex items-center justify-between hover:bg-surface-800/50 transition-colors cursor-pointer ${isClosed ? 'opacity-70 hover:opacity-100' : ''}`}
                  onClick={() => navigate(isClosed ? `/screening/result/${session.id}` : `/screening/${session.id}/documents`)}
                >
                  <div className="flex items-center space-x-4">
                    <div className={`px-3 py-1 rounded-full text-xs font-medium flex items-center ${getStatusColor(session.status)}`}>
                      {isClosed && <CheckCircle className="w-3 h-3 mr-1" />}
                      {session.status.replace(/_/g, ' ')}
                    </div>
                    <div>
                      <div className="text-sm font-medium text-white font-mono">{session.session_uuid.split('-')[0].toUpperCase()}</div>
                      <div className="text-xs text-surface-400">Started {new Date(session.started_at).toLocaleTimeString()}</div>
                    </div>
                  </div>
                  <div className="flex items-center text-surface-400 hover:text-white transition-colors">
                    <span className="text-sm mr-2">{isClosed ? 'View Details' : 'Resume'}</span>
                    <ChevronRight className="w-5 h-5" />
                  </div>
                </motion.div>
              );
            })
          )}
        </motion.div>
      </div>
    </div>
  );
};
