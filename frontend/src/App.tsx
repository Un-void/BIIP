import { Routes, Route, Navigate } from 'react-router-dom';
import { Layout } from '@/components/Layout/Layout';
import { LoginPage } from '@/pages/LoginPage';
import { DashboardPage } from '@/pages/DashboardPage';
import { NewScreeningPage } from '@/pages/NewScreeningPage';
import { DocumentCapturePage } from '@/pages/DocumentCapturePage';
import { BiometricCapturePage } from '@/pages/BiometricCapturePage';
import { ScreeningResultPage } from '@/pages/ScreeningResultPage';
import { AuditPage } from '@/pages/AuditPage';
import { SyncStatusPage } from '@/pages/SyncStatusPage';

function App() {
  // Simple auth check for demo
  const isAuthenticated = !!localStorage.getItem('token');

  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      
      <Route path="/" element={isAuthenticated ? <Layout /> : <Navigate to="/login" />}>
        <Route index element={<DashboardPage />} />
        <Route path="screening/new" element={<NewScreeningPage />} />
        <Route path="screening/:sessionId/documents" element={<DocumentCapturePage />} />
        <Route path="screening/:sessionId/biometrics" element={<BiometricCapturePage />} />
        <Route path="screening/:sessionId/results" element={<ScreeningResultPage />} />
        
        <Route path="audit" element={<AuditPage />} />
        <Route path="sync" element={<SyncStatusPage />} />
      </Route>
    </Routes>
  );
}

export default App;
