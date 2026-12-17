import { useState } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AppHeader } from './components/AppHeader';
import { ToastProvider } from './components/Toast';
import { ExpertRequestsPage } from './pages/ExpertRequestsPage';
import { KnowledgeAdminPage } from './pages/KnowledgeAdminPage';
import { SearchPage } from './pages/SearchPage';

function Application() {
  const [uiLanguage, setUiLanguage] = useState<'en' | 'hi'>('en');

  return (
    <BrowserRouter>
      <ToastProvider>
        <div className="app-shell">
          <AppHeader uiLanguage={uiLanguage} onLanguageChange={setUiLanguage} />
          <Routes>
            <Route path="/" element={<SearchPage uiLanguage={uiLanguage} />} />
            <Route path="/admin" element={<KnowledgeAdminPage />} />
            <Route path="/expert-requests" element={<ExpertRequestsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </div>
      </ToastProvider>
    </BrowserRouter>
  );
}

export default Application;
