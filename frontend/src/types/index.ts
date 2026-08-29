export interface Officer {
  id: number;
  badge_number: string;
  full_name: string;
  rank: string;
  station: string;
  is_supervisor: boolean;
}

export interface Session {
  id: number;
  session_uuid: string;
  officer_id: number;
  station: string;
  lane?: string;
  status: 'OPEN' | 'DOCUMENTS_CAPTURED' | 'BIOMETRIC_CAPTURED' | 'SCREENING_COMPLETE' | 'CLOSED';
  started_at: string;
  completed_at?: string;
}

export interface Document {
  id: number;
  session_id: number;
  doc_type: string;
  image_path?: string;
  extracted_fields?: Record<string, any>;
  mrz_data?: Record<string, any>;
  ocr_confidence?: number;
  validation_passed?: boolean;
  validation_issues?: {
    violations: Array<{ field: string; rule: string; message: string }>;
    total: number;
  };
  tamper_flags?: {
    risk_level: string;
    flags: Array<any>;
    flag_count: number;
  };
  ocr_status: string;
  validation_status: string;
  tamper_status: string;
}

export interface EvidenceAtom {
  id: number;
  session_id: number;
  source: string;
  category: string;
  finding: string;
  detail?: string;
  score_contribution: number;
  weight: number;
  verdict: 'SUPPORTS_CLEAR' | 'RAISES_CONCERN' | 'NEUTRAL' | 'INSUFFICIENT';
  payload?: any;
  freshness_state?: 'VERIFIED_FRESH' | 'VERIFIED_STALE' | 'UNAVAILABLE' | 'CONFIRMED_ADVERSE';
  created_at: string;
}

export interface ScreeningResult {
  session_id: number;
  recommendation: 'LOW_CONCERN' | 'SECONDARY_INSPECTION' | 'HIGH_CONCERN' | 'INSUFFICIENT_EVIDENCE';
  overall_score: number;
  confidence: number;
  atoms: EvidenceAtom[];
  identity_graph?: any;
  flags: Record<string, boolean>;
  generated_at: string;
}
