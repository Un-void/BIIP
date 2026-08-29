interface RecommendationBadgeProps {
  recommendation: 'LOW_CONCERN' | 'SECONDARY_INSPECTION' | 'HIGH_CONCERN' | 'INSUFFICIENT_EVIDENCE';
  size?: 'sm' | 'md' | 'lg';
}

export const RecommendationBadge = ({ recommendation, size = 'md' }: RecommendationBadgeProps) => {
  const getConfig = () => {
    switch (recommendation) {
      case 'LOW_CONCERN':
        return { label: 'Low Concern', color: 'bg-status-clear/10 text-status-clear border-status-clear/30', shadow: 'shadow-[0_0_15px_rgba(16,185,129,0.2)]' };
      case 'SECONDARY_INSPECTION':
        return { label: 'Secondary Inspection', color: 'bg-status-secondary/10 text-status-secondary border-status-secondary/30', shadow: 'shadow-[0_0_15px_rgba(245,158,11,0.2)]' };
      case 'HIGH_CONCERN':
        return { label: 'High Concern', color: 'bg-status-high/10 text-status-high border-status-high/30', shadow: 'shadow-[0_0_15px_rgba(239,68,68,0.2)]' };
      case 'INSUFFICIENT_EVIDENCE':
        return { label: 'Insufficient Evidence', color: 'bg-surface-800 text-surface-300 border-surface-600', shadow: '' };
      default:
        return { label: 'Unknown', color: 'bg-surface-800 text-surface-300 border-surface-600', shadow: '' };
    }
  };

  const config = getConfig();
  
  const sizeClasses = {
    sm: 'text-xs px-2 py-1',
    md: 'text-sm px-3 py-1.5',
    lg: 'text-base px-4 py-2 font-bold uppercase tracking-wider',
  };

  return (
    <span className={`inline-flex items-center justify-center border rounded-full font-medium ${config.color} ${sizeClasses[size]} ${config.shadow} transition-all`}>
      {config.label}
    </span>
  );
};
