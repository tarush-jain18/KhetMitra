import { ArrowUpRight, BadgeCheck, Languages, Sprout } from 'lucide-react';
import type { Advisory } from '../types/api';

export function AdvisoryCard({ advisory }: { advisory: Advisory }) {
  const freshness = advisory.metadata?.freshness_note;

  return (
    <article className="advisory-card">
      <div className="advisory-topline">
        <div className="advisory-category"><Sprout size={14} /> {advisory.category}</div>
        {typeof advisory.relevance === 'number' && (
          <span className="match-score">Match {advisory.relevance.toFixed(2)}</span>
        )}
      </div>
      <h3>{advisory.topic || 'Agricultural advisory'}</h3>
      <div className="advisory-meta">
        <span><Sprout size={14} /> {advisory.crop}</span>
        <span><Languages size={14} /> {advisory.language}</span>
        {advisory.verification_status === 'source_verified' && (
          <span className="verified-label"><BadgeCheck size={14} /> Source checked</span>
        )}
      </div>
      <p className="advisory-content">{advisory.content}</p>
      {typeof freshness === 'string' && <p className="freshness-note">{freshness}</p>}
      <div className="source-block">
        <div>
          <span className="source-eyebrow">SOURCE</span>
          <strong>{advisory.source_name}</strong>
          <small>Reuse status: {advisory.source_license || 'not stated'}</small>
        </div>
        <a href={advisory.source_url} target="_blank" rel="noreferrer" aria-label={`Open source: ${advisory.source_name}`}>
          View source <ArrowUpRight size={15} />
        </a>
      </div>
    </article>
  );
}
