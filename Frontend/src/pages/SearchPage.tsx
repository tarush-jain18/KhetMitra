import { useEffect, useState, type FormEvent } from 'react';
import {
  ArrowDownRight,
  ArrowRight,
  Check,
  CircleHelp,
  Clock3,
  Leaf,
  Search,
  Send,
  ShieldCheck,
  Sparkles,
  X,
} from 'lucide-react';
import { AdvisoryCard } from '../components/AdvisoryCard';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { useToast } from '../components/Toast';
import { useSearch } from '../hooks/useSearch';
import { errorMessage } from '../services/apiClient';
import { submitExpertRequest } from '../services/knowledgeApi';
import type { SimilarQuestion } from '../types/api';

const questionLanguages = [
  ['auto', 'Auto detect'],
  ['hi', 'Hindi'],
  ['en', 'English'],
  ['te', 'Telugu'],
  ['ta', 'Tamil'],
  ['bn', 'Bengali'],
  ['mr', 'Marathi'],
];

const advisoryLanguages = [
  ['', 'Any language'],
  ['hi', 'Hindi'],
  ['en', 'English'],
  ['te', 'Telugu'],
  ['ta', 'Tamil'],
  ['bn', 'Bengali'],
  ['mr', 'Marathi'],
];

const categories = [
  ['', 'All topics'],
  ['general', 'General'],
  ['irrigation', 'Irrigation'],
  ['nutrient-management', 'Nutrient management'],
  ['fertilizer', 'Fertilizer'],
  ['disease', 'Crop health'],
  ['pest', 'Pest management'],
  ['weather', 'Weather'],
];

function SelectField({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: string;
  options: string[][];
  onChange: (value: string) => void;
}) {
  return (
    <label className="field-label">
      <span>{label}</span>
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        {options.map(([optionValue, optionLabel]) => (
          <option value={optionValue} key={optionValue}>{optionLabel}</option>
        ))}
      </select>
    </label>
  );
}

function SimilarQuestionCard({
  item,
  selected,
  loading,
  onClick,
}: {
  item: SimilarQuestion;
  selected: boolean;
  loading: boolean;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      className={`similar-card ${selected ? 'similar-card-selected' : ''}`}
      onClick={onClick}
      disabled={loading}
      title="Search this question"
      aria-label={`Search this question: ${item.question}`}
      aria-pressed={selected}
    >
      <span className="similar-mark"><CircleHelp size={19} /></span>
      <span className="similar-copy">
        <span className="similar-question">{item.question}</span>
        <span className="similar-meta">{item.language} <i /> Similarity {item.relevance.toFixed(2)}</span>
      </span>
      <span className="similar-action" aria-hidden="true">
        {selected && loading ? <span className="mini-spinner" /> : selected ? <Check size={18} /> : <Search size={18} />}
      </span>
    </button>
  );
}

function ExpertRequestDialog({
  question,
  language,
  onClose,
}: {
  question: string;
  language: string;
  onClose: () => void;
}) {
  const toast = useToast();
  const [contact, setContact] = useState('');
  const [sending, setSending] = useState(false);

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setSending(true);
    try {
      await submitExpertRequest({ question, language, ...(contact.trim() ? { contact: contact.trim() } : {}) });
      toast.success('Your question was sent for expert review.');
      onClose();
    } catch (error) {
      toast.error(errorMessage(error, 'Could not submit the question. Please try again.'));
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="dialog-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose(); }}>
      <section className="dialog-card" role="dialog" aria-modal="true" aria-labelledby="expert-dialog-title">
        <button className="dialog-close" onClick={onClose} aria-label="Close dialog"><X size={19} /></button>
        <span className="dialog-icon"><Leaf size={22} /></span>
        <p className="eyebrow">A HUMAN EXPERT WILL FOLLOW UP</p>
        <h2 id="expert-dialog-title">Send your question to an expert</h2>
        <p className="dialog-question">“{question}”</p>
        <form onSubmit={submit}>
          <label className="field-label">
            <span>Phone or email <em>optional</em></span>
            <input value={contact} onChange={(event) => setContact(event.target.value)} maxLength={200} placeholder="How can an expert reach you?" />
          </label>
          <div className="dialog-actions">
            <button type="button" className="button button-secondary" onClick={onClose}>Cancel</button>
            <button type="submit" className="button button-primary" disabled={sending}>
              {sending ? <span className="button-spinner" /> : <Send size={17} />}
              {sending ? 'Sending…' : 'Submit question'}
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}

export function SearchPage({ uiLanguage }: { uiLanguage: 'en' | 'hi' }) {
  const searchState = useSearch();
  const toast = useToast();
  const [showExpertDialog, setShowExpertDialog] = useState(false);

  useEffect(() => {
    if (searchState.error) toast.error(searchState.error);
  }, [searchState.error, toast]);

  const submit = (event: FormEvent) => {
    event.preventDefault();
    void searchState.search();
  };

  const copy = uiLanguage === 'hi'
    ? {
        title: <>अपनी भाषा में पूछें।<br />पूरे भारत का ज्ञान पाएँ।</>,
        description: 'विश्वसनीय कृषि सलाह खोजें। सलाह अपनी मूल भाषा और स्रोत के साथ दिखाई जाती है।',
        placeholder: 'उदाहरण: मेरी गेहूँ की फसल पीली हो रही है, क्या करूँ?',
        search: 'कृषि सलाह खोजें',
      }
    : {
        title: <>Ask in your language.<br />Find knowledge across India.</>,
        description: 'Search trusted agricultural advisories. Results stay in their original language and include their source.',
        placeholder: 'For example: My wheat crop is turning yellow. What should I do?',
        search: 'Search agricultural knowledge',
      };

  return (
    <main className="page-shell search-page">
      <section className="hero-panel">
        <div className="hero-copy">
          <p className="eyebrow"><span className="eyebrow-dot" /> FIELD KNOWLEDGE, GROUNDED IN SOURCES</p>
          <h1>{copy.title}</h1>
          <p className="hero-description">{copy.description}</p>
          <div className="hero-trust-row">
            <span><ShieldCheck size={16} /> Source-checked advice</span>
            <span><Sparkles size={16} /> Cross-language search</span>
          </div>
        </div>
        <div className="hero-art" aria-hidden="true">
          <div className="art-orbit art-orbit-one" />
          <div className="art-orbit art-orbit-two" />
          <div className="art-sun" />
          <div className="art-leaf art-leaf-left"><Leaf size={76} strokeWidth={1.2} /></div>
          <div className="art-leaf art-leaf-right"><Leaf size={84} strokeWidth={1.2} /></div>
          <div className="art-stem" />
          <div className="art-search"><Search size={24} /></div>
        </div>
      </section>

      <section className="search-panel" aria-labelledby="search-heading">
        <div className="section-heading search-heading">
          <div>
            <p className="eyebrow">START WITH YOUR QUESTION</p>
            <h2 id="search-heading">What’s happening in your field?</h2>
          </div>
          <span className="param2-note"><span className="status-dot" /> Powered by Param 2</span>
        </div>

        <form onSubmit={submit}>
          <label className="query-label" htmlFor="farm-query">Your question</label>
          <div className="query-input-wrap">
            <textarea
              id="farm-query"
              value={searchState.query}
              onChange={(event) => searchState.setQuery(event.target.value)}
              placeholder={copy.placeholder}
              minLength={2}
              maxLength={2000}
              rows={3}
            />
            <span className="query-input-icon"><Search size={20} /></span>
          </div>

          <div className="filter-grid">
            <SelectField label="Question language" value={searchState.filters.language} options={questionLanguages} onChange={(value) => searchState.updateFilter('language', value)} />
            <label className="field-label">
              <span>Crop</span>
              <input value={searchState.filters.crop} onChange={(event) => searchState.updateFilter('crop', event.target.value)} placeholder="Any crop" />
            </label>
            <label className="field-label">
              <span>Topic</span>
              <input value={searchState.filters.topic} onChange={(event) => searchState.updateFilter('topic', event.target.value)} placeholder="Any topic" />
            </label>
            <SelectField label="Advisory language" value={searchState.filters.advisory_language} options={advisoryLanguages} onChange={(value) => searchState.updateFilter('advisory_language', value)} />
            <SelectField label="Category" value={searchState.filters.category} options={categories} onChange={(value) => searchState.updateFilter('category', value)} />
          </div>

          <div className="search-actions">
            <p className="form-hint"><ShieldCheck size={15} /> Advice comes from attributed source documents.</p>
            <button className="button button-primary search-submit" type="submit" disabled={searchState.loading || searchState.query.trim().length < 2}>
              {searchState.loading ? <span className="button-spinner" /> : <Search size={18} />}
              {searchState.loading ? 'Finding advisories…' : copy.search}
              {!searchState.loading && <ArrowRight size={17} />}
            </button>
          </div>
        </form>
      </section>

      {(searchState.error || searchState.message || searchState.latency !== null || searchState.results.length > 0) && (
        <section className="results-section" aria-live="polite">
          <div className="section-heading results-heading">
            <div>
              <p className="eyebrow">FROM TRUSTED SOURCES</p>
              <h2>Search results</h2>
            </div>
            {searchState.latency !== null && (
              <div className="result-count">
                <span>{searchState.results.length} {searchState.results.length === 1 ? 'advisory' : 'advisories'}</span>
                <span className="latency"><Clock3 size={14} /> {Math.round(searchState.latency)} ms</span>
              </div>
            )}
          </div>

          {searchState.error && <div className="inline-alert alert-error" role="alert">{searchState.error}</div>}
          {searchState.message && <div className="inline-alert alert-empty"><CircleHelp size={19} /> {searchState.message}</div>}
          {searchState.loading && <LoadingSkeleton />}
          {!searchState.loading && searchState.results.map((item) => <AdvisoryCard key={item.id} advisory={item} />)}

          {searchState.similar.length > 0 && (
            <div className="similar-section">
              <div className="similar-heading">
                <div>
                  <p className="eyebrow">KEEP EXPLORING</p>
                  <h3>Similar farmer questions</h3>
                </div>
                <span className="similar-tip"><ArrowDownRight size={16} /> Tap a question to search it</span>
              </div>
              <div className="similar-grid">
                {searchState.similar.map((item) => (
                  <SimilarQuestionCard
                    key={`${item.id}-${item.language}-${item.question}`}
                    item={item}
                    selected={searchState.selectedQuestion === item.question}
                    loading={searchState.loading}
                    onClick={() => searchState.searchSimilar(item)}
                  />
                ))}
              </div>
            </div>
          )}

          {!searchState.loading && searchState.message && searchState.query.trim().length >= 2 && (
            <button className="button button-secondary escalate-button" onClick={() => setShowExpertDialog(true)}>
              <Send size={17} /> Ask an agricultural expert
            </button>
          )}
        </section>
      )}

      {!searchState.loading && searchState.latency === null && !searchState.error && (
        <section className="welcome-note">
          <div className="welcome-note-icon"><Leaf size={20} /></div>
          <div><strong>Practical advice, with its source attached.</strong><span>Ask in Hindi, English or another supported language. Retrieved advisories stay in the language they were published in.</span></div>
        </section>
      )}

      {showExpertDialog && searchState.query.trim() && (
        <ExpertRequestDialog
          question={searchState.query.trim()}
          language={searchState.filters.language}
          onClose={() => setShowExpertDialog(false)}
        />
      )}
      <footer className="page-footer">KHETMITRA <span>·</span> FARMER KNOWLEDGE, CONNECTED</footer>
    </main>
  );
}
