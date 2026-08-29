import { Clock, ShieldAlert, CheckCircle, WifiOff } from 'lucide-react';

interface FreshnessIndicatorProps {
  state: 'VERIFIED_FRESH' | 'VERIFIED_STALE' | 'UNAVAILABLE' | 'CONFIRMED_ADVERSE';
  detail?: string;
}

export const FreshnessIndicator = ({ state, detail }: FreshnessIndicatorProps) => {
  const getConfig = () => {
    switch (state) {
      case 'VERIFIED_FRESH':
        return { label: 'Verified Fresh', color: 'text-status-fresh', bg: 'bg-status-fresh/10', border: 'border-status-fresh/30', icon: CheckCircle };
      case 'VERIFIED_STALE':
        return { label: 'Verified Stale', color: 'text-status-stale', bg: 'bg-status-stale/10', border: 'border-status-stale/30', icon: Clock };
      case 'UNAVAILABLE':
        return { label: 'Verification Unavailable', color: 'text-status-unavailable', bg: 'bg-status-unavailable/10', border: 'border-status-unavailable/30', icon: WifiOff };
      case 'CONFIRMED_ADVERSE':
        return { label: 'Confirmed Adverse', color: 'text-status-adverse', bg: 'bg-status-adverse/10', border: 'border-status-adverse/30', icon: ShieldAlert };
      default:
        return { label: 'Unknown', color: 'text-surface-400', bg: 'bg-surface-800', border: 'border-surface-700', icon: Clock };
    }
  };

  const config = getConfig();
  const Icon = config.icon;

  return (
    <div className={`inline-flex flex-col border rounded-lg p-3 ${config.bg} ${config.border}`}>
      <div className="flex items-center space-x-2">
        <Icon className={`w-5 h-5 ${config.color}`} />
        <span className={`font-semibold ${config.color}`}>{config.label}</span>
      </div>
      {detail && <div className="text-xs text-surface-300 mt-1 ml-7">{detail}</div>}
    </div>
  );
};
