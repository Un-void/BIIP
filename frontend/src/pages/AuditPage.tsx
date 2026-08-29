import { useState, useEffect } from 'react';
import api from '@/services/api';

export const AuditPage = () => {
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const officerStr = localStorage.getItem('officer');
        if (officerStr) {
          const officer = JSON.parse(officerStr);
          const res = await api.get(`/audit/officer/${officer.officer_id}?limit=100`);
          setLogs(res.data);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchLogs();
  }, []);

  return (
    <div className="max-w-6xl mx-auto">
      <h1 className="text-2xl font-bold text-white mb-6">Immutable Audit Trail</h1>
      
      <div className="card">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-surface-300">
            <thead className="text-xs text-surface-400 uppercase bg-surface-850 border-b border-surface-800">
              <tr>
                <th className="px-6 py-4">Timestamp (UTC)</th>
                <th className="px-6 py-4">Event Type</th>
                <th className="px-6 py-4">Session ID</th>
                <th className="px-6 py-4">Data Payload</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr><td colSpan={4} className="text-center py-8">Loading logs...</td></tr>
              ) : logs.length === 0 ? (
                <tr><td colSpan={4} className="text-center py-8">No audit events found.</td></tr>
              ) : (
                logs.map((log) => (
                  <tr key={log.id} className="border-b border-surface-800 hover:bg-surface-800/50">
                    <td className="px-6 py-3 font-mono text-xs">{new Date(log.timestamp).toISOString().replace('T', ' ').substring(0, 19)}</td>
                    <td className="px-6 py-3 font-semibold text-brand-400">{log.event_type}</td>
                    <td className="px-6 py-3 font-mono">{log.session_id || '-'}</td>
                    <td className="px-6 py-3">
                      <pre className="text-[10px] bg-surface-950 p-2 rounded max-w-md overflow-hidden text-ellipsis whitespace-nowrap">
                        {JSON.stringify(log.event_data)}
                      </pre>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
