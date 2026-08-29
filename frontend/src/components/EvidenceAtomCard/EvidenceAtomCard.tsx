import { EvidenceAtom } from '@/types';
import { CheckCircle2, AlertOctagon, HelpCircle, Info } from 'lucide-react';

interface EvidenceAtomCardProps {
  atom: EvidenceAtom;
}

export const EvidenceAtomCard = ({ atom }: EvidenceAtomCardProps) => {
  const getVerdictConfig = (verdict: string) => {
    switch (verdict) {
      case 'SUPPORTS_CLEAR':
        return { color: 'text-status-clear', bg: 'bg-status-clear/10', border: 'border-status-clear/20', icon: CheckCircle2 };
      case 'RAISES_CONCERN':
        return { color: 'text-status-high', bg: 'bg-status-high/10', border: 'border-status-high/20', icon: AlertOctagon };
      case 'INSUFFICIENT':
        return { color: 'text-status-insufficient', bg: 'bg-status-insufficient/10', border: 'border-status-insufficient/20', icon: HelpCircle };
      default:
        return { color: 'text-surface-400', bg: 'bg-surface-800', border: 'border-surface-700', icon: Info };
    }
  };

  const config = getVerdictConfig(atom.verdict);
  const Icon = config.icon;

  return (
    <div className={`p-4 rounded-lg border ${config.border} ${config.bg} flex items-start transition-all hover:bg-opacity-20`}>
      <Icon className={`w-5 h-5 mt-0.5 mr-3 shrink-0 ${config.color}`} />
      <div className="flex-1 min-w-0">
        <div className="flex justify-between items-start mb-1">
          <h4 className="text-sm font-semibold text-white uppercase tracking-wider">{atom.source.replace(/_/g, ' ')}</h4>
          <span className={`text-xs font-mono font-bold ${atom.score_contribution > 0 ? 'text-status-clear' : atom.score_contribution < 0 ? 'text-status-high' : 'text-surface-400'}`}>
            {atom.score_contribution > 0 ? '+' : ''}{atom.score_contribution} pts
          </span>
        </div>
        <p className="text-sm text-surface-200 mb-1">{atom.finding}</p>
        {atom.detail && <p className="text-xs text-surface-400 mt-1">{atom.detail}</p>}
      </div>
    </div>
  );
};
