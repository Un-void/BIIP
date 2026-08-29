import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { sessionService } from '@/services/sessionService';
import { authService } from '@/services/authService';
import { ArrowRight, Terminal } from 'lucide-react';

export const NewScreeningPage = () => {
  const officer = authService.getCurrentOfficer();
  const [station, setStation] = useState(officer?.station || 'Terminal 1');
  const [lane, setLane] = useState('Lane 4');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleStartSession = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const session = await sessionService.create(station, lane);
      navigate(`/screening/${session.id}/documents`);
    } catch (err) {
      console.error('Failed to start session', err);
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto mt-10 animate-slide-in">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold tracking-tight text-white">Initialize Screening</h1>
        <p className="text-surface-400 mt-2">Start a new traveler screening session.</p>
      </div>

      <div className="card p-8">
        <form onSubmit={handleStartSession} className="space-y-6">
          <div className="bg-surface-850 p-4 rounded-lg border border-surface-800 flex items-center space-x-4">
            <div className="p-3 bg-brand-500/10 text-brand-400 rounded-full">
              <Terminal className="w-6 h-6" />
            </div>
            <div>
              <div className="text-sm text-surface-400">Officer on Duty</div>
              <div className="font-semibold text-white">{officer?.full_name} ({officer?.badge_number})</div>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-surface-300 mb-2">Station / Checkpoint</label>
              <input
                type="text"
                value={station}
                onChange={(e) => setStation(e.target.value)}
                required
                className="input-field"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-surface-300 mb-2">Lane / Counter</label>
              <input
                type="text"
                value={lane}
                onChange={(e) => setLane(e.target.value)}
                className="input-field"
              />
            </div>
          </div>

          <div className="pt-4 border-t border-surface-800 flex justify-end">
            <button
              type="submit"
              disabled={loading}
              className="btn-primary flex items-center shadow-[0_0_15px_rgba(99,102,241,0.3)] w-full justify-center text-lg py-3"
            >
              {loading ? 'Initializing...' : 'Begin Document Capture'}
              <ArrowRight className="w-5 h-5 ml-2" />
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
