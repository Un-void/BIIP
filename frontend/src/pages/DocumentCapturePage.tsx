import { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { documentService } from '@/services/documentService';
import { sessionService } from '@/services/sessionService';
import { Document, Session } from '@/types';
import { DocumentCard } from '@/components/DocumentCard/DocumentCard';
import { Upload, Camera, ArrowRight, Loader2, AlertCircle } from 'lucide-react';

export const DocumentCapturePage = () => {
  const { sessionId } = useParams();
  const navigate = useNavigate();
  const [session, setSession] = useState<Session | null>(null);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [docType, setDocType] = useState('PASSPORT');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (sessionId) {
      loadData(parseInt(sessionId));
    }
  }, [sessionId]);

  const loadData = async (id: number) => {
    try {
      const sess = await sessionService.get(id);
      setSession(sess);
      const docs = await documentService.listBySession(id);
      setDocuments(docs);
    } catch (err) {
      setError('Failed to load session data');
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !sessionId) return;
    
    setLoading(true);
    setError('');
    
    try {
      // 1. Upload
      const uploadRes = await documentService.upload(parseInt(sessionId), docType, file);
      
      // 2. Refresh list to show PENDING doc
      let docs = await documentService.listBySession(parseInt(sessionId));
      setDocuments(docs);
      
      // 3. Process
      await documentService.process(uploadRes.document_id);
      
      // 4. Final refresh
      docs = await documentService.listBySession(parseInt(sessionId));
      setDocuments(docs);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Document processing failed');
    } finally {
      setLoading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6 animate-fade-in">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-2xl font-bold text-white">Document Capture</h1>
          <p className="text-surface-400 text-sm">Session: <span className="font-mono text-brand-400">{session?.session_uuid.split('-')[0]}</span></p>
        </div>
        
        <div className="flex space-x-2">
          <div className="w-3 h-3 rounded-full bg-brand-500"></div>
          <div className="w-3 h-3 rounded-full bg-surface-700"></div>
          <div className="w-3 h-3 rounded-full bg-surface-700"></div>
        </div>
      </div>

      {error && (
        <div className="bg-status-high/10 border border-status-high/30 text-status-high p-4 rounded-lg flex items-center">
          <AlertCircle className="w-5 h-5 mr-3 shrink-0" />
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1 space-y-6">
          <div className="card p-6 border-brand-500/30">
            <h3 className="font-semibold text-white mb-4">Add Document</h3>
            
            <select 
              value={docType}
              onChange={(e) => setDocType(e.target.value)}
              className="input-field mb-4"
              disabled={loading}
            >
              <option value="PASSPORT">Passport (TD3)</option>
              <option value="VISA">Visa</option>
              <option value="NATIONAL_ID">National ID / Aadhaar</option>
              <option value="DRIVING_LICENCE">Driving Licence</option>
              <option value="PERMIT">Travel Permit</option>
            </select>

            <div className="space-y-3">
              <input 
                type="file" 
                ref={fileInputRef} 
                onChange={handleFileUpload} 
                className="hidden" 
                accept="image/*"
              />
              <button 
                onClick={() => fileInputRef.current?.click()}
                disabled={loading}
                className="w-full btn-secondary flex items-center justify-center py-3"
              >
                {loading ? <Loader2 className="w-5 h-5 animate-spin mr-2" /> : <Upload className="w-5 h-5 mr-2" />}
                {loading ? 'Processing...' : 'Upload Image'}
              </button>
              
              <button disabled className="w-full btn-secondary flex items-center justify-center py-3 opacity-50 cursor-not-allowed border-dashed">
                <Camera className="w-5 h-5 mr-2" />
                Live Capture (Demo)
              </button>
            </div>
          </div>

          <div className="bg-surface-900 border border-surface-800 rounded-lg p-4 text-sm text-surface-400">
            <p className="mb-2"><strong>BIIP requires cross-validation.</strong></p>
            <p>Upload at least two documents (e.g. Passport + Visa) to enable identity graph consistency checks.</p>
          </div>
        </div>

        <div className="lg:col-span-2">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {documents.length === 0 ? (
              <div className="col-span-full h-64 border-2 border-dashed border-surface-700 rounded-xl flex flex-col items-center justify-center text-surface-500">
                <Upload className="w-10 h-10 mb-3 opacity-50" />
                <p>No documents captured yet</p>
              </div>
            ) : (
              documents.map(doc => (
                <DocumentCard key={doc.id} document={doc} />
              ))
            )}
          </div>
        </div>
      </div>

      <div className="pt-6 border-t border-surface-800 flex justify-end">
        <button
          onClick={() => navigate(`/screening/${sessionId}/biometrics`)}
          disabled={documents.length === 0}
          className="btn-primary flex items-center px-8"
        >
          Continue to Biometrics
          <ArrowRight className="w-5 h-5 ml-2" />
        </button>
      </div>
    </div>
  );
};
