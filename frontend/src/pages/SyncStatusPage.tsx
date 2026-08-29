import { useState, useEffect } from 'react';
import api from '@/services/api';
import { Wifi, WifiOff, RefreshCw, Server, AlertCircle } from 'lucide-react';

export const SyncStatusPage = () => {
  const [status, setStatus] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [pushing, setPushing] = useState(false);
  const [result, setResult] = useState<any>(null);

  const fetchStatus = async () => {
    try {
      const res = await api.get('/sync/status');
      setStatus(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 5000); // Auto refresh
    return () => clearInterval(interval);
  }, []);

  const handlePush = async () => {
    setPushing(true);
    setResult(null);
    try {
      const res = await api.post('/sync/push');
      setResult(res.data);
      fetchStatus();
    } catch (err) {
      setResult({ message: 'Push request failed' });
    } finally {
      setPushing(false);
    }
  };

  if (loading && !status) return <div className="p-8 text-center">Loading...</div>;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold text-white mb-2">Offline Sync Status</h1>
      <p className="text-surface-400 mb-8">BIIP continues to operate fully offline. Data is queued here for transmission to the central authoritative server when connectivity returns.</p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card p-6 flex flex-col items-center justify-center space-y-4">
          <div className={`p-4 rounded-full ${status?.is_online ? 'bg-status-clear/20 text-status-clear' : 'bg-status-stale/20 text-status-stale'} relative`}>
            {status?.is_online ? (
              <Wifi className="w-12 h-12" />
            ) : (
              <WifiOff className="w-12 h-12" />
            )}
            {status?.is_online && <span className="absolute top-0 right-0 w-4 h-4 bg-status-clear border-2 border-surface-900 rounded-full animate-ping"></span>}
          </div>
          <h2 className="text-xl font-bold text-white">{status?.is_online ? 'System Online' : 'System Offline'}</h2>
          <p className="text-surface-400 text-center max-w-xs">
            {status?.is_online 
              ? 'Connected to central infrastructure. Queue can be flushed.' 
              : 'Operating on local database. Central verification uses cached data (stale mode).'}
          </p>
        </div>

        <div className="space-y-6">
          <div className="card p-6 bg-surface-850">
            <h3 className="font-semibold text-white mb-4 flex items-center">
              <Server className="w-5 h-5 mr-2 text-brand-400" />
              Sync Queue
            </h3>
            
            <div className="space-y-4">
              <div className="flex justify-between items-center p-3 bg-surface-900 rounded-lg border border-surface-700">
                <span className="text-surface-300">Pending Uploads</span>
                <span className={`font-mono text-lg font-bold ${status?.pending_count > 0 ? 'text-status-secondary' : 'text-surface-400'}`}>
                  {status?.pending_count || 0}
                </span>
              </div>
              
              <div className="flex justify-between items-center p-3 bg-surface-900 rounded-lg border border-surface-700">
                <span className="text-surface-300">Failed / Retrying</span>
                <span className={`font-mono text-lg font-bold ${status?.failed_count > 0 ? 'text-status-high' : 'text-surface-400'}`}>
                  {status?.failed_count || 0}
                </span>
              </div>

              <div className="text-xs text-surface-500 text-center pt-2">
                Last synced: {status?.last_synced_at ? new Date(status?.last_synced_at).toLocaleString() : 'Never'}
              </div>
            </div>
          </div>

          <button 
            onClick={handlePush}
            disabled={!status?.is_online || pushing || status?.pending_count === 0}
            className="w-full btn-primary py-3 flex justify-center items-center disabled:opacity-50"
          >
            {pushing ? <RefreshCw className="w-5 h-5 mr-2 animate-spin" /> : <RefreshCw className="w-5 h-5 mr-2" />}
            {pushing ? 'Syncing with Central...' : 'Force Sync Now'}
          </button>
          
          {result && (
            <div className="p-3 bg-surface-800 rounded-lg border border-surface-700 text-sm text-center text-white">
              {result.message}
            </div>
          )}
        </div>
      </div>
      
      <div className="mt-8 bg-surface-800/50 p-4 rounded-lg border border-surface-700 flex items-start">
        <AlertCircle className="w-5 h-5 text-brand-400 mr-3 shrink-0 mt-0.5" />
        <div className="text-sm text-surface-300">
          <strong className="text-white">SIH Innovation Feature:</strong> BIIP's offline-first architecture ensures border checkpoints never stop functioning during network outages. Local AI models (OCR, Face, Validation) continue working identically, while authoritative DB checks gracefully degrade to "VERIFIED_STALE" state.
        </div>
      </div>
    </div>
  );
};
