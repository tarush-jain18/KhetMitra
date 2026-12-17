import { NavLink } from 'react-router-dom';
import { BookOpenCheck, ClipboardList, Globe2, Search } from 'lucide-react';
import { Brand } from './Brand';

interface Props {
  uiLanguage: 'en' | 'hi';
  onLanguageChange: (language: 'en' | 'hi') => void;
}

export function AppHeader({ uiLanguage, onLanguageChange }: Props) {
  return (
    <header className="site-header">
      <div className="header-inner">
        <Brand tagline={uiLanguage === 'hi' ? 'खेती की सही जानकारी, अपनी भाषा में।' : 'The right farming knowledge, in your language.'} />
        <nav className="main-nav" aria-label="Main navigation">
          <NavLink to="/" end aria-label="Ask KhetMitra" className={({ isActive }) => `nav-link ${isActive ? 'nav-link-active' : ''}`}>
            <Search size={16} /> <span>{uiLanguage === 'hi' ? 'खोजें' : 'Ask KhetMitra'}</span>
          </NavLink>
          <NavLink to="/admin" aria-label="Knowledge base" className={({ isActive }) => `nav-link ${isActive ? 'nav-link-active' : ''}`}>
            <BookOpenCheck size={16} /> <span>{uiLanguage === 'hi' ? 'ज्ञान कोष' : 'Knowledge base'}</span>
          </NavLink>
          <NavLink to="/expert-requests" aria-label="Expert inbox" className={({ isActive }) => `nav-link ${isActive ? 'nav-link-active' : ''}`}>
            <ClipboardList size={16} /> <span>{uiLanguage === 'hi' ? 'विशेषज्ञ इनबॉक्स' : 'Expert inbox'}</span>
          </NavLink>
        </nav>
        <div className="language-switcher" aria-label="Interface language">
          <Globe2 size={16} />
          <button
            type="button"
            className={uiLanguage === 'en' ? 'language-active' : ''}
            onClick={() => onLanguageChange('en')}
            aria-pressed={uiLanguage === 'en'}
          >
            EN
          </button>
          <span aria-hidden="true">/</span>
          <button
            type="button"
            className={uiLanguage === 'hi' ? 'language-active' : ''}
            onClick={() => onLanguageChange('hi')}
            aria-pressed={uiLanguage === 'hi'}
          >
            हिं
          </button>
        </div>
        <div className="mobile-brand"><Brand compact /></div>
      </div>
    </header>
  );
}
