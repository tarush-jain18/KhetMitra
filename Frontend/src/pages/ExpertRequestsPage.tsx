import { useRef, useState, type FormEvent } from 'react';
import { Check, ClipboardList, LockKeyhole, MessageSquareReply, RefreshCw } from 'lucide-react';
import { useAdminToken } from '../hooks/useAdminToken';
import { errorMessage } from '../services/apiClient';
import { listExpertRequests, replyToExpertRequest } from '../services/knowledgeApi';
import type { ExpertRequest } from '../types/api';
import { useToast } from '../components/Toast';

export function ExpertRequestsPage() {
  const toast = useToast();
  const { token, setToken } = useAdminToken();
  const [items, setItems] = useState<ExpertRequest[]>([]);
  const [loaded, setLoaded] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [replyFor, setReplyFor] = useState<string | null>(null);
  const [reply, setReply] = useState('');
  const requestInFlight = useRef(false);

  const load = async () => {
    if (requestInFlight.current) return;
    if (!token.trim()) {
      setError('Enter the backend admin token to load expert requests.');
      return;
    }
    requestInFlight.current = true;
    setLoading(true);
    setError(null);
    try {
      setItems(await listExpertRequests(token.trim()));
      setLoaded(true);
    } catch (requestError) {
      setError(errorMessage(requestError, 'Could not load expert requests.'));
    } finally {
      setLoading(false);
      requestInFlight.current = false;
    }
  };

  const submitReply = async (event: FormEvent) => {
    event.preventDefault();
    if (!replyFor || reply.trim().length < 2 || !token.trim()) return;
    setLoading(true);
    try {
      await replyToExpertRequest(replyFor, reply.trim(), token.trim());
      toast.success('Expert reply saved.');
      setReplyFor(null);
      setReply('');
      await load();
    } catch (requestError) {
      toast.error(errorMessage(requestError, 'Could not save the expert reply.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="page-shell admin-page">
      <div className="page-title-row">
        <div><p className="eyebrow">FARMER FOLLOW-UP</p><h1>Expert inbox</h1><p className="page-lede">Review questions that need a human agricultural expert.</p></div>
        <div className="count-pill"><ClipboardList size={17} /> {loaded ? items.length : '—'} requests</div>
      </div>

      <section className="admin-card inbox-card">
        <div className="inbox-toolbar">
          <label className="field-label token-field"><span><LockKeyhole size={14} /> Backend admin token</span><input type="password" value={token} onChange={(event) => setToken(event.target.value)} autoComplete="current-password" placeholder="Protected admin access" /></label>
          <button className="button button-primary" onClick={() => void load()} disabled={loading}>
            {loading ? <span className="button-spinner" /> : <RefreshCw size={16} />}{loading ? 'Loading…' : 'Load requests'}
          </button>
        </div>
        {error && <div className="inline-alert alert-error" role="alert">{error}</div>}
        {!loading && items.length === 0 && !error && <div className="admin-empty">Load the inbox to see pending farmer questions.</div>}
        <div className="request-list">
          {items.map((item) => (
            <article className="request-card" key={item.id}>
              <div className="request-card-top"><span className={`status-badge ${item.status === 'reviewed' ? 'status-verified' : 'status-pending'}`}>{item.status}</span><time>{item.created_at ? new Date(item.created_at + (item.created_at.endsWith('Z') ? '' : 'Z')).toLocaleString() : ''}</time></div>
              <h2>{item.question}</h2>
              <p className="request-meta">{item.language} · {item.contact || 'No contact provided'}</p>
              {item.reply && <div className="reply-saved"><Check size={16} /><span><strong>Expert response</strong>{item.reply}</span></div>}
              {!item.reply && (replyFor === item.id ? (
                <form className="reply-form" onSubmit={submitReply}>
                  <label className="field-label"><span>Expert-reviewed response</span><textarea value={reply} onChange={(event) => setReply(event.target.value)} minLength={2} maxLength={4000} rows={4} required placeholder="Write an expert-reviewed response." /></label>
                  <div className="reply-actions"><button type="button" className="button button-secondary" onClick={() => { setReplyFor(null); setReply(''); }}>Cancel</button><button type="submit" className="button button-primary" disabled={loading || reply.trim().length < 2}>{loading ? <span className="button-spinner" /> : <MessageSquareReply size={16} />} Save reply</button></div>
                </form>
              ) : <button className="button button-secondary reply-open" onClick={() => { setReplyFor(item.id); setReply(''); }}><MessageSquareReply size={16} /> Write a reply</button>)}
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}
