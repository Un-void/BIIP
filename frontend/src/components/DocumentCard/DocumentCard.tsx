import { Document } from '@/types';
import { FileText, CheckCircle, AlertTriangle, Clock } from 'lucide-react';

interface DocumentCardProps {
  document: Document;
}

export const DocumentCard = ({ document }: DocumentCardProps) => {
  const isProcessed = document.ocr_status === 'DONE';
  const hasIssues = document.validation_passed === false || (document.tamper_flags && document.tamper_flags.risk_level !== 'NONE');

  return (
    <div className={`card transition-all ${hasIssues ? 'border-status-high/50 shadow-[0_0_15px_rgba(239,68,68,0.1)]' : ''}`}>
      <div className="p-4 border-b border-surface-800 flex justify-between items-center bg-surface-850">
        <div className="flex items-center">
          <FileText className="w-5 h-5 text-brand-400 mr-2" />
          <h3 className="font-semibold text-white">{document.doc_type}</h3>
        </div>
        <div>
          {isProcessed ? (
            hasIssues ? (
              <span className="flex items-center text-xs font-medium text-status-high bg-status-high/10 px-2 py-1 rounded-full border border-status-high/20">
                <AlertTriangle className="w-3 h-3 mr-1" />
                Issues Detected
              </span>
            ) : (
              <span className="flex items-center text-xs font-medium text-status-clear bg-status-clear/10 px-2 py-1 rounded-full border border-status-clear/20">
                <CheckCircle className="w-3 h-3 mr-1" />
                Verified
              </span>
            )
          ) : (
             <span className="flex items-center text-xs font-medium text-surface-400 bg-surface-800 px-2 py-1 rounded-full">
              <Clock className="w-3 h-3 mr-1 animate-spin-slow" />
              Processing
            </span>
          )}
        </div>
      </div>
      
      <div className="p-4">
        {document.image_path ? (
           // Note: In a real app we'd fetch the image via a secure endpoint. For prototype, we assume it's served statically or base64.
           <div className="w-full h-40 bg-surface-800 rounded-lg mb-4 flex items-center justify-center overflow-hidden border border-surface-700">
              <span className="text-surface-400 text-sm">Image Data</span>
           </div>
        ) : (
          <div className="w-full h-40 bg-surface-800 rounded-lg mb-4 flex items-center justify-center border border-surface-700 border-dashed">
            <span className="text-surface-500 text-sm">No Image</span>
          </div>
        )}

        {isProcessed && document.extracted_fields && (
          <div className="space-y-2 text-sm">
            {Object.entries(document.extracted_fields).slice(0, 4).map(([key, value]) => (
              <div key={key} className="flex justify-between">
                <span className="text-surface-400 capitalize">{key.replace(/_/g, ' ')}</span>
                <span className="text-white font-medium text-right truncate max-w-[150px]" title={String(value)}>{String(value)}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
