import { useEffect, useState, type FormEvent } from 'react';
import { BadgeCheck, BookOpenCheck, ExternalLink, LockKeyhole, Plus, RefreshCw } from 'lucide-react';
import { useAdminToken } from '../hooks/useAdminToken';
import { errorMessage } from '../services/apiClient';
import { createAdvisory, listAdvisories } from '../services/knowledgeApi';
import type { Advisory } from '../types/api';
import { useToast } from '../components/Toast';

const languageOptions = [
  ['hi', 'Hindi'], ['en', 'English'], ['te', 'Telugu'], ['ta', 'Tamil'],
  ['bn', 'Bengali'], ['mr', 'Marathi'],
];
const categoryOptions = [
  ['general', 'General'], ['irrigation', 'Irrigation'],
  ['nutrient-management', 'Nutrient management'], ['fertilizer', 'Fertilizer'],
  ['disease', 'Crop health'], ['pest', 'Pest management'], ['weather', 'Weather'],
];

export function KnowledgeAdminPage() {
  const toast = useToast();
  const { token, setToken } = useAdminToken();
  const [items, setItems] = useState<Advisory[]>([]);
  const [count, setCount] = useState(0);
  const [listLoading, setListLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [language, setLanguage] = useState('hi');
  const [category, setCategory] = useState('general');

  const refresh = async () => {
    setListLoading(true);
    setError(null);
    try {
      const response = await listAdvisories();
      setItems(response.items);
      setCount(response.count);
    } catch (requestError) {
      setError(errorMessage(requestError, 'Could not load the advisory list.'));
    } finally {
      setListLoading(false);
    }
  };

  useEffect(() => { void refresh(); }, []);

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!token.trim()) {
      toast.error('Enter the backend admin token to add an advisory.');
      return;
    }
    const form = new FormData(event.currentTarget);
    const formElement = event.currentTarget;
    const payload = {
      crop: String(form.get('crop') ?? '').trim(),
      topic: String(form.get('topic') ?? '').trim(),
      language,
      content: String(form.get('content') ?? '').trim(),
      source_name: String(form.get('source_name') ?? '').trim(),
      source_url: String(form.get('source_url') ?? '').trim(),
      source_license: String(form.get('source_license') ?? '').trim(),
      category,
      metadata: {},
    };

    setSaving(true);
    try {
      const created = await createAdvisory(payload, token.trim());
      toast.success(
        created.verification_status === 'unverified'
          ? 'Added for review. This advisory stays out of farmer search until its source is verified.'
          : 'Advisory added successfully.',
      );
      formElement.reset();
      await refresh();
    } catch (requestError) {
      toast.error(errorMessage(requestError, 'Could not add the advisory. Check the source and try again.'));
    } finally {
      setSaving(false);
    }
  };

  return (
    <main className="page-shell admin-page">
      <div className="page-title-row">
        <div>
          <p className="eyebrow">CURATE ATTRIBUTED KNOWLEDGE</p>
          <h1>Knowledge base</h1>
          <p className="page-lede">Review source details before adding an advisory to KhetMitra.</p>
        </div>
        <div className="count-pill"><BookOpenCheck size={17} /> {count} advisories</div>
      </div>

      <div className="admin-layout">
        <section className="admin-card">
          <div className="admin-card-heading">
            <span className="admin-heading-icon"><Plus size={19} /></span>
            <div><h2>Add an advisory</h2><p>Keep the original language and include the exact source URL.</p></div>
          </div>
          <div className="admin-note"><BadgeCheck size={17} /><span>The backend creates a Param 2 embedding. New submissions remain <strong>unverified</strong> until provenance is reviewed.</span></div>
          <form className="admin-form" onSubmit={submit}>
            <label className="field-label"><span>Crop</span><input name="crop" required maxLength={100} placeholder="e.g. wheat" /></label>
            <label className="field-label"><span>Topic</span><input name="topic" required maxLength={120} placeholder="e.g. first irrigation" /></label>
            <div className="form-grid-two">
              <label className="field-label"><span>Language</span><select value={language} onChange={(event) => setLanguage(event.target.value)}>{languageOptions.map(([value, label]) => <option value={value} key={value}>{label}</option>)}</select></label>
              <label className="field-label"><span>Category</span><select value={category} onChange={(event) => setCategory(event.target.value)}>{categoryOptions.map(([value, label]) => <option value={value} key={value}>{label}</option>)}</select></label>
            </div>
            <label className="field-label"><span>Original advisory text</span><textarea name="content" required minLength={10} maxLength={12000} rows={5} placeholder="Paste the source wording in its original language." /></label>
            <label className="field-label"><span>Source name</span><input name="source_name" required maxLength={200} placeholder="ICAR institute, SAU or KVK" /></label>
            <label className="field-label"><span>Original source URL</span><input name="source_url" type="url" required placeholder="https://…" /></label>
            <label className="field-label"><span>Licence or reuse status</span><input name="source_license" required maxLength={200} defaultValue="Not stated" /></label>
            <label className="field-label"><span><LockKeyhole size={14} /> Backend admin token</span><input type="password" value={token} onChange={(event) => setToken(event.target.value)} autoComplete="current-password" placeholder="Used only for protected admin requests" /></label>
            <button className="button button-primary admin-submit" type="submit" disabled={saving}>
              {saving ? <span className="button-spinner" /> : <Plus size={17} />}
              {saving ? 'Embedding with Param 2…' : 'Submit for source review'}
            </button>
          </form>
        </section>

        <section className="admin-card advisory-list-card">
          <div className="admin-card-heading">
            <span className="admin-heading-icon"><BookOpenCheck size={19} /></span>
            <div><h2>Stored advisories</h2><p>Search includes only source-verified entries.</p></div>
            <button className="icon-button refresh-button" onClick={() => void refresh()} disabled={listLoading} title="Refresh advisory list"><RefreshCw size={17} /></button>
          </div>
          {error && <div className="inline-alert alert-error" role="alert">{error}</div>}
          {listLoading ? <div className="loading-inline"><span className="button-spinner" /> Loading advisories…</div> : items.length === 0 ? <div className="admin-empty">No advisories are stored yet.</div> : (
            <div className="advisory-list">
              {items.map((item) => (
                <article className="advisory-list-item" key={item.id}>
                  <div className="list-item-title"><div><strong>{item.topic}</strong><span>{item.crop} · {item.language} · {item.category}</span></div><span className={`status-badge ${item.verification_status === 'source_verified' ? 'status-verified' : 'status-unverified'}`}>{item.verification_status ?? 'unverified'}</span></div>
                  <p>{item.content}</p>
                  <a href={item.source_url} target="_blank" rel="noreferrer">{item.source_name}<ExternalLink size={14} /></a>
                </article>
              ))}
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
