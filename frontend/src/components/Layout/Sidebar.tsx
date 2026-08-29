import { Link, useLocation } from 'react-router-dom';
import { LayoutDashboard, Users, FileSearch, History, RefreshCw, ShieldAlert } from 'lucide-react';

export const Sidebar = () => {
  const location = useLocation();

  const navItems = [
    { icon: LayoutDashboard, label: 'Dashboard', path: '/' },
    { icon: Users, label: 'New Screening', path: '/screening/new' },
    { icon: FileSearch, label: 'Active Sessions', path: '/sessions' },
    { icon: History, label: 'Audit Log', path: '/audit' },
    { icon: RefreshCw, label: 'Sync Status', path: '/sync' },
  ];

  return (
    <div className="w-64 bg-surface-900 border-r border-surface-800 flex flex-col">
      <div className="h-16 flex items-center px-6 border-b border-surface-800">
        <ShieldAlert className="w-8 h-8 text-brand-500 mr-3" />
        <span className="text-xl font-bold tracking-tight text-white">BIIP</span>
      </div>
      
      <nav className="flex-1 px-4 py-6 space-y-2">
        {navItems.map((item) => {
          const isActive = location.pathname === item.path;
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center px-4 py-3 rounded-lg transition-colors ${
                isActive 
                  ? 'bg-brand-600/10 text-brand-400 border border-brand-500/20' 
                  : 'text-surface-300 hover:bg-surface-800 hover:text-white'
              }`}
            >
              <item.icon className="w-5 h-5 mr-3" />
              <span className="font-medium">{item.label}</span>
            </Link>
          );
        })}
      </nav>
      
      <div className="p-4 border-t border-surface-800">
        <div className="text-xs text-surface-400 text-center">
          SIH 2026 Prototype
        </div>
      </div>
    </div>
  );
};
