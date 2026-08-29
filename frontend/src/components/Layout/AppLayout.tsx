import { ReactNode } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { LayoutDashboard, FileText, Settings, LogOut, ShieldAlert } from 'lucide-react';
import { authService } from '@/services/authService';

export const AppLayout = ({ children }: { children: ReactNode }) => {
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    authService.logout();
    navigate('/login');
  };

  const navItems = [
    { name: 'Dashboard', path: '/', icon: LayoutDashboard },
    { name: 'Reports', path: '/reports', icon: FileText },
    { name: 'Settings', path: '/settings', icon: Settings },
  ];

  return (
    <div className="min-h-screen bg-surface-950 flex text-surface-50 font-sans selection:bg-brand-500/30">
      {/* Sidebar */}
      <aside className="w-64 bg-surface-900 border-r border-surface-800 flex flex-col hidden md:flex z-10 shadow-2xl">
        <div className="h-16 flex items-center px-6 border-b border-surface-800 shrink-0">
          <ShieldAlert className="w-8 h-8 text-brand-500 mr-3" />
          <span className="text-xl font-bold tracking-tight text-white">BIIP</span>
        </div>
        
        <nav className="flex-1 py-6 px-4 space-y-2">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path;
            const Icon = item.icon;
            return (
              <button
                key={item.name}
                onClick={() => navigate(item.path)}
                className={`w-full flex items-center px-4 py-3 rounded-lg transition-all duration-200 ${
                  isActive 
                    ? 'bg-brand-500/10 text-brand-400 font-semibold shadow-[inset_2px_0_0_0_theme(colors.brand.500)]' 
                    : 'text-surface-400 hover:bg-surface-800 hover:text-white'
                }`}
              >
                <Icon className={`w-5 h-5 mr-3 ${isActive ? 'text-brand-400' : 'text-surface-400'}`} />
                {item.name}
              </button>
            );
          })}
        </nav>

        <div className="p-4 border-t border-surface-800 shrink-0">
          <button 
            onClick={handleLogout}
            className="w-full flex items-center px-4 py-3 rounded-lg text-surface-400 hover:bg-status-high/10 hover:text-status-high transition-colors"
          >
            <LogOut className="w-5 h-5 mr-3" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col min-w-0 h-screen overflow-y-auto">
        <div className="md:hidden h-16 border-b border-surface-800 bg-surface-900 flex items-center justify-between px-4">
           <div className="flex items-center">
             <ShieldAlert className="w-6 h-6 text-brand-500 mr-2" />
             <span className="text-lg font-bold">BIIP</span>
           </div>
           <button onClick={handleLogout} className="text-surface-400 p-2">
             <LogOut className="w-5 h-5" />
           </button>
        </div>
        <div className="flex-1 p-4 md:p-8 relative">
           {/* Decorative blurred background elements for the cybersecurity feel */}
           <div className="absolute top-[-10%] left-[-5%] w-[40%] h-[30%] bg-brand-600/10 rounded-full blur-[120px] pointer-events-none fixed"></div>
           <div className="absolute bottom-[-10%] right-[-5%] w-[40%] h-[30%] bg-indigo-600/10 rounded-full blur-[120px] pointer-events-none fixed"></div>
           
           <div className="relative z-10">
             {children}
           </div>
        </div>
      </main>
    </div>
  );
};
