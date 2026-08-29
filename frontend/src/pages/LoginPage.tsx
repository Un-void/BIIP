import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { authService } from '@/services/authService';
import { ShieldAlert, Loader2 } from 'lucide-react';

export const LoginPage = () => {
  const [badgeNumber, setBadgeNumber] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    
    try {
      await authService.login(badgeNumber, password);
      navigate('/');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed. Please check credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-surface-950 flex flex-col justify-center py-12 sm:px-6 lg:px-8 relative overflow-hidden">
      {/* Background decoration */}
      <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-brand-600/20 rounded-full blur-[100px] pointer-events-none"></div>
      <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-brand-800/20 rounded-full blur-[100px] pointer-events-none"></div>

      <div className="sm:mx-auto sm:w-full sm:max-w-md z-10">
        <div className="flex justify-center">
          <div className="p-4 bg-surface-900 rounded-2xl shadow-xl border border-surface-800 inline-block">
             <ShieldAlert className="w-12 h-12 text-brand-500" />
          </div>
        </div>
        <h2 className="mt-6 text-center text-3xl font-extrabold text-white tracking-tight">
          BIIP Checkpoint
        </h2>
        <p className="mt-2 text-center text-sm text-surface-400">
          Border Identity Intelligence Platform
        </p>
      </div>

      <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md z-10">
        <div className="bg-surface-900 py-8 px-4 shadow-2xl sm:rounded-xl border border-surface-800 sm:px-10">
          <form className="space-y-6" onSubmit={handleLogin}>
            {error && (
              <div className="bg-status-high/10 border border-status-high/30 text-status-high text-sm p-3 rounded-lg text-center">
                {error}
              </div>
            )}
            
            <div>
              <label htmlFor="badge" className="block text-sm font-medium text-surface-300">
                Officer Badge Number
              </label>
              <div className="mt-1">
                <input
                  id="badge"
                  name="badge"
                  type="text"
                  required
                  value={badgeNumber}
                  onChange={(e) => setBadgeNumber(e.target.value)}
                  className="input-field"
                  placeholder="e.g. DEMO001"
                />
              </div>
            </div>

            <div>
              <label htmlFor="password" className="block text-sm font-medium text-surface-300">
                Password
              </label>
              <div className="mt-1">
                <input
                  id="password"
                  name="password"
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="input-field"
                  placeholder="••••••••"
                />
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center">
                <input
                  id="remember-me"
                  name="remember-me"
                  type="checkbox"
                  className="h-4 w-4 text-brand-500 focus:ring-brand-500 border-surface-700 rounded bg-surface-800"
                />
                <label htmlFor="remember-me" className="ml-2 block text-sm text-surface-300">
                  Remember terminal
                </label>
              </div>
            </div>

            <div>
              <button
                type="submit"
                disabled={loading}
                className="w-full flex justify-center py-3 px-4 border border-transparent rounded-lg shadow-sm text-sm font-medium text-white bg-brand-600 hover:bg-brand-500 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-brand-500 focus:ring-offset-surface-900 disabled:opacity-50 disabled:cursor-not-allowed transition-all hover:shadow-[0_0_15px_rgba(99,102,241,0.4)]"
              >
                {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Authenticate'}
              </button>
            </div>
            
            <div className="mt-6 text-center text-xs text-surface-500 border-t border-surface-800 pt-4">
              <p>Demo Credentials: Badge: <span className="font-mono text-brand-400">DEMO001</span> Password: <span className="font-mono text-brand-400">demo1234</span></p>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};
