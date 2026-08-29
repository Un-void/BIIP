import { LogOut, Bell, Wifi, WifiOff } from 'lucide-react';
import { authService } from '@/services/authService';
import { useNavigate } from 'react-router-dom';
import { useState, useEffect } from 'react';
import api from '@/services/api';

export const Header = () => {
  const navigate = useNavigate();
  const officer = authService.getCurrentOfficer();
  const [isOnline, setIsOnline] = useState(true);

  useEffect(() => {
    const checkOnline = async () => {
      try {
        await api.get('/health');
        setIsOnline(true);
      } catch (e) {
        setIsOnline(false);
      }
    };
    checkOnline();
    const interval = setInterval(checkOnline, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleLogout = () => {
    authService.logout();
    navigate('/login');
  };

  return (
    <header className="h-16 bg-surface-900 border-b border-surface-800 flex items-center justify-between px-6 z-10">
      <div className="flex items-center">
        {/* Placeholder for breadcrumbs or title */}
      </div>
      
      <div className="flex items-center space-x-6">
        <div className="flex items-center">
          {isOnline ? (
            <span className="flex items-center text-status-clear text-sm">
              <Wifi className="w-4 h-4 mr-2" />
              Online
            </span>
          ) : (
            <span className="flex items-center text-status-stale text-sm">
              <WifiOff className="w-4 h-4 mr-2" />
              Offline Mode
            </span>
          )}
        </div>
        
        <button className="text-surface-300 hover:text-white transition-colors relative">
          <Bell className="w-5 h-5" />
          <span className="absolute -top-1 -right-1 w-2.5 h-2.5 bg-brand-500 rounded-full border-2 border-surface-900"></span>
        </button>

        <div className="flex items-center pl-6 border-l border-surface-700">
          <div className="mr-4 text-right">
            <div className="text-sm font-medium text-white">{officer?.full_name || 'Officer'}</div>
            <div className="text-xs text-surface-400">{officer?.badge_number || 'ID-0000'}</div>
          </div>
          <button 
            onClick={handleLogout}
            className="p-2 text-surface-300 hover:text-white hover:bg-surface-800 rounded-lg transition-colors"
            title="Logout"
          >
            <LogOut className="w-5 h-5" />
          </button>
        </div>
      </div>
    </header>
  );
};
