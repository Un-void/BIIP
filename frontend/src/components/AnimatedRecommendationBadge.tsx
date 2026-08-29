import { motion } from 'framer-motion';
import { RecommendationBadge } from '@/components/RecommendationBadge/RecommendationBadge';

type RecommendationType = "LOW_CONCERN" | "SECONDARY_INSPECTION" | "HIGH_CONCERN" | "INSUFFICIENT_EVIDENCE";

export const AnimatedRecommendationBadge = ({ recommendation, size }: { recommendation: string; size?: 'sm' | 'md' | 'lg' }) => {
  const variants = {
    hidden: { opacity: 0, scale: 0.8 },
    visible: { opacity: 1, scale: 1, transition: { duration: 0.6, ease: 'easeOut' } },
  };

  return (
    <motion.div initial="hidden" animate="visible" variants={variants as any}>
      <RecommendationBadge recommendation={recommendation as RecommendationType} size={size} />
    </motion.div>
  );
};
