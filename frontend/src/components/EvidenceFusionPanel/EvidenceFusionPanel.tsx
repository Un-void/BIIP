import { EvidenceAtom } from '@/types';
import { EvidenceAtomCard } from '../EvidenceAtomCard/EvidenceAtomCard';

interface EvidenceFusionPanelProps {
  atoms: EvidenceAtom[];
  overallScore: number;
}

export const EvidenceFusionPanel = ({ atoms, overallScore }: EvidenceFusionPanelProps) => {
  // Sort atoms by absolute score contribution to show most impactful first
  const sortedAtoms = [...atoms].sort((a, b) => Math.abs(b.score_contribution) - Math.abs(a.score_contribution));

  return (
    <div className="flex flex-col h-full bg-surface-900 border border-surface-800 rounded-xl overflow-hidden shadow-xl">
      <div className="p-4 border-b border-surface-800 bg-surface-850 flex justify-between items-center">
        <h3 className="font-semibold text-white">Explainable Evidence Trail</h3>
        <div className="text-sm font-mono">
          Score: <span className={overallScore >= 50 ? 'text-status-clear' : overallScore > 0 ? 'text-status-secondary' : 'text-status-high'}>{overallScore.toFixed(1)}</span>
        </div>
      </div>
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {sortedAtoms.map((atom) => (
          <EvidenceAtomCard key={atom.id} atom={atom} />
        ))}
        {atoms.length === 0 && (
          <div className="text-center text-surface-400 py-8">No evidence atoms generated yet.</div>
        )}
      </div>
    </div>
  );
};
