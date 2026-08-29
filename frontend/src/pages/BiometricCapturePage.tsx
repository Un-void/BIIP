import { useState, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { biometricService } from '@/services/biometricService';
import { Camera, ArrowRight, Loader2, UserCheck, ShieldAlert } from 'lucide-react';

export const BiometricCapturePage = () => {
  const { sessionId } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [captureResult, setCaptureResult] = useState<any>(null);
  const [verifyResult, setVerifyResult] = useState<any>(null);
  const [error, setError] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleCapture = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !sessionId) return;
    
    setLoading(true);
    setError('');
    
    try {
      const res = await biometricService.capture(parseInt(sessionId), file);
      setCaptureResult(res);
      if (res.face_detected) {
        const vRes = await biometricService.verify(parseInt(sessionId));
        setVerifyResult(vRes);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Biometric processing failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-fade-in">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-2xl font-bold text-white">Biometric Verification</h1>
          <p className="text-surface-400 text-sm">Session: <span className="font-mono text-brand-400">{sessionId}</span></p>
        </div>
        <div className="flex space-x-2">
          <div className="w-3 h-3 rounded-full bg-brand-500"></div>
          <div className="w-3 h-3 rounded-full bg-brand-500"></div>
          <div className="w-3 h-3 rounded-full bg-surface-700"></div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        <div className="card p-6 flex flex-col items-center justify-center min-h-[400px]">
          {captureResult ? (
            <div className="text-center w-full">
              <div className="w-48 h-48 mx-auto bg-surface-800 rounded-full border-4 border-brand-500 flex items-center justify-center mb-6 overflow-hidden relative">
                 {/* Placeholder for captured face crop */}
                 <UserCheck className="w-16 h-16 text-brand-400" />
                 {captureResult.liveness_passed && (
                   <div className="absolute bottom-2 right-2 bg-status-clear text-white text-xs font-bold px-2 py-1 rounded-full border-2 border-surface-800">
                     LIVE
                   </div>
                 )}
              </div>
              
              <div className="space-y-3 max-w-xs mx-auto">
                <div className="flex justify-between items-center p-2 bg-surface-850 rounded">
                  <span className="text-surface-300 text-sm">Quality Score</span>
                  <span className={`font-mono font-bold ${captureResult.quality_passed ? 'text-status-clear' : 'text-status-high'}`}>
                    {(captureResult.quality_score * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="flex justify-between items-center p-2 bg-surface-850 rounded">
                  <span className="text-surface-300 text-sm">Liveness (Prototype)</span>
                  <span className={`font-mono font-bold ${captureResult.liveness_passed ? 'text-status-clear' : 'text-status-high'}`}>
                    {(captureResult.liveness_score * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            </div>
          ) : (
            <div className="text-center">
              <div className="w-32 h-32 mx-auto bg-surface-800 rounded-full flex items-center justify-center mb-6">
                <Camera className="w-12 h-12 text-surface-500" />
              </div>
              <h3 className="text-lg font-semibold text-white mb-2">Live Face Capture</h3>
              <p className="text-surface-400 text-sm mb-6 max-w-xs text-center">Capture a live photo of the traveler to verify against documents.</p>
              
              <input type="file" ref={fileInputRef} onChange={handleCapture} className="hidden" accept="image/*" />
              <button 
                onClick={() => fileInputRef.current?.click()}
                disabled={loading}
                className="btn-primary w-full py-3"
              >
                {loading ? <Loader2 className="w-5 h-5 animate-spin mx-auto" /> : 'Capture Photo'}
              </button>
            </div>
          )}
        </div>

        <div className="space-y-6">
          <div className="card p-6 bg-surface-850 border-brand-500/20">
            <h3 className="font-semibold text-white mb-4 flex items-center">
              <UserCheck className="w-5 h-5 mr-2 text-brand-400" />
              Verification Results
            </h3>
            
            {!verifyResult ? (
              <div className="text-center py-8 text-surface-500 text-sm">
                Awaiting capture to perform 1:N cross-document verification...
              </div>
            ) : (
              <div className="space-y-4">
                <div className={`p-4 rounded-lg border flex items-start ${verifyResult.match ? 'bg-status-clear/10 border-status-clear/30' : 'bg-status-high/10 border-status-high/30'}`}>
                  {verifyResult.match ? (
                     <UserCheck className="w-8 h-8 text-status-clear mr-3 shrink-0" />
                  ) : (
                     <ShieldAlert className="w-8 h-8 text-status-high mr-3 shrink-0" />
                  )}
                  <div>
                    <h4 className={`font-bold ${verifyResult.match ? 'text-status-clear' : 'text-status-high'}`}>
                      {verifyResult.match ? 'IDENTITY VERIFIED' : 'IDENTITY MISMATCH'}
                    </h4>
                    <p className="text-sm text-surface-300 mt-1">
                      Matched against {verifyResult.compared_documents.join(', ')}
                    </p>
                  </div>
                </div>

                <div className="flex justify-between items-center py-2 border-b border-surface-800">
                  <span className="text-surface-300 text-sm">Similarity Score</span>
                  <span className="font-mono text-white">{(verifyResult.similarity_score * 100).toFixed(1)}%</span>
                </div>
                <div className="flex justify-between items-center py-2 border-b border-surface-800">
                  <span className="text-surface-300 text-sm">Confidence</span>
                  <span className="font-mono text-white">{verifyResult.confidence}</span>
                </div>
              </div>
            )}
          </div>
          
          {error && (
            <div className="bg-status-high/10 text-status-high p-4 rounded-lg border border-status-high/30 text-sm">
              {error}
            </div>
          )}
        </div>
      </div>

      <div className="pt-6 border-t border-surface-800 flex justify-end">
        <button
          onClick={() => navigate(`/screening/${sessionId}/results`)}
          disabled={!verifyResult}
          className="btn-primary flex items-center px-8 shadow-[0_0_15px_rgba(99,102,241,0.3)]"
        >
          Generate Final Recommendation
          <ArrowRight className="w-5 h-5 ml-2" />
        </button>
      </div>
    </div>
  );
};
