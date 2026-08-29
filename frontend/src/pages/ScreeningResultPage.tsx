import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { screeningService } from '@/services/screeningService';
import { sessionService } from '@/services/sessionService';
import { ScreeningResult } from '@/types';
import { EvidenceFusionPanel } from '@/components/EvidenceFusionPanel/EvidenceFusionPanel';
import { IdentityGraphView } from '@/components/IdentityGraphView/IdentityGraphView';
import { RecommendationBadge } from '@/components/RecommendationBadge/RecommendationBadge';
import { ShieldCheck, Loader2 } from 'lucide-react';

export const ScreeningResultPage = () => {
  const { sessionId } = useParams();
  const navigate = useNavigate();
  const [result, setResult] = useState<ScreeningResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isClosing, setIsClosing] = useState(false);

  useEffect(() => {
    if (sessionId) {
      runScreening(parseInt(sessionId));
    }
  }, [sessionId]);

  const runScreening = async (id: number) => {
    try {
      // First try to get existing, if not, run it
      let res;
      try {
        res = await screeningService.getResult(id);
      } catch (e) {
        res = await screeningService.run(id);
      }
      setResult(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate screening result');
    } finally {
      setLoading(false);
    }
  };

  const handleDecision = async (decision: string) => {
    if (!sessionId) return;
    setIsClosing(true);
    try {
      await sessionService.close(parseInt(sessionId), decision);
      navigate('/');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to close session');
      setIsClosing(false);
    }
  };

  if (loading) {
    return (
      <div className="h-[80vh] flex flex-col items-center justify-center">
        <div className="relative">
           <div className="w-24 h-24 border-4 border-surface-800 border-t-brand-500 rounded-full animate-spin"></div>
           <ShieldCheck className="w-10 h-10 text-brand-500 absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2" />
        </div>
        <h2 className="text-xl font-semibold text-white mt-6">Fusing Evidence Graph...</h2>
        <p className="text-surface-400 text-sm mt-2">Correlating OCR, Biometrics, and Authority Data</p>
      </div>
    );
  }

  if (error || !result) {
    return <div className="text-status-high p-4 bg-status-high/10 rounded-lg">{error || 'No result'}</div>;
  }

  return (
    <div className="max-w-7xl mx-auto space-y-6 animate-slide-in">
      {/* Header & Recommendation */}
      <div className="card p-6 bg-gradient-to-r from-surface-900 to-surface-850 flex flex-col md:flex-row justify-between items-center gap-6 border-b-4 border-b-brand-500">
        <div>
          <h1 className="text-2xl font-bold text-white mb-2">Screening Recommendation</h1>
          <div className="flex space-x-4 text-sm text-surface-400">
            <span>Session: <span className="font-mono text-white">{sessionId}</span></span>
            <span>Confidence: <span className="font-mono text-white">{(result.confidence * 100).toFixed(1)}%</span></span>
          </div>
        </div>
        <div className="flex flex-col items-end">
          <RecommendationBadge recommendation={result.recommendation} size="lg" />
          <div className="mt-2 text-sm text-surface-400">
            Final decision remains with the authorized officer
          </div>
        </div>
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-[600px]">
        {/* Left: Identity Graph */}
        <div className="lg:col-span-2 flex flex-col space-y-4">
          <h2 className="text-lg font-semibold text-white px-2">Cross-Document Identity Graph</h2>
          <div className="flex-1 bg-surface-900 rounded-xl border border-surface-800 overflow-hidden shadow-lg relative">
            <IdentityGraphView graphData={result.identity_graph} />
            
            {/* Overlay Flags Summary */}
            <div className="absolute top-4 right-4 bg-surface-900/90 backdrop-blur border border-surface-700 p-4 rounded-lg shadow-xl w-64">
              <h4 className="text-xs font-bold text-surface-400 uppercase tracking-wider mb-3">Critical Flags</h4>
              <ul className="space-y-2 text-sm">
                <li className="flex justify-between">
                  <span className="text-surface-300">Document Tampering</span>
                  <span className={result.flags.tamper ? 'text-status-high font-bold' : 'text-status-clear'}>{result.flags.tamper ? 'DETECTED' : 'Clear'}</span>
                </li>
                <li className="flex justify-between">
                  <span className="text-surface-300">Biometric Mismatch</span>
                  <span className={result.flags.biometric_mismatch ? 'text-status-high font-bold' : 'text-status-clear'}>{result.flags.biometric_mismatch ? 'DETECTED' : 'Clear'}</span>
                </li>
                <li className="flex justify-between">
                  <span className="text-surface-300">Data Consistency</span>
                  <span className={result.flags.doc_inconsistency ? 'text-status-high font-bold' : 'text-status-clear'}>{result.flags.doc_inconsistency ? 'CONFLICT' : 'Clear'}</span>
                </li>
                <li className="flex justify-between">
                  <span className="text-surface-300">Watchlist Status</span>
                  <span className={result.flags.watchlist_hit ? 'text-status-high font-bold' : 'text-status-clear'}>{result.flags.watchlist_hit ? 'HIT' : 'Clear'}</span>
                </li>
              </ul>
            </div>
          </div>
        </div>

        {/* Right: Evidence Trail */}
        <div className="lg:col-span-1 h-full">
          <EvidenceFusionPanel atoms={result.atoms} overallScore={result.overall_score} />
        </div>
      </div>

        {/* Officer Action */}
        <div className="card p-6 mt-8">
          <h3 className="text-lg font-semibold text-white mb-6">Officer Decision</h3>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <button
              onClick={() => handleDecision('CLEAR')}
              disabled={isClosing}
              className="w-full py-3 bg-status-clear/20 text-status-clear hover:bg-status-clear/30 border border-status-clear/50 rounded-lg font-bold transition-colors disabled:opacity-50 flex items-center justify-center"
            >
              {isClosing ? <Loader2 className="w-5 h-5 animate-spin mr-2" /> : null}
              CLEAR TRAVELER
            </button>
            <button
              onClick={() => handleDecision('REFER')}
              disabled={isClosing}
              className="w-full py-3 bg-status-secondary/20 text-status-secondary hover:bg-status-secondary/30 border border-status-secondary/50 rounded-lg font-bold transition-colors disabled:opacity-50 flex items-center justify-center"
            >
              {isClosing ? <Loader2 className="w-5 h-5 animate-spin mr-2" /> : null}
              REFER TO SECONDARY
            </button>
            <button
              onClick={() => handleDecision('DETAIN')}
              disabled={isClosing}
              className="w-full py-3 bg-status-high/20 text-status-high hover:bg-status-high/30 border border-status-high/50 rounded-lg font-bold transition-colors disabled:opacity-50 flex items-center justify-center"
            >
              {isClosing ? <Loader2 className="w-5 h-5 animate-spin mr-2" /> : null}
              DETAIN / REFUSE
            </button>
          </div>
        </div>
    </div>
  );
};
