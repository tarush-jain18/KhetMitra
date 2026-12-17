import { Link } from 'react-router-dom';
import mark from '../assets/khetmitra-mark.svg';

export function Brand({
  compact = false,
  tagline = 'खेती की सही जानकारी, अपनी भाषा में।',
}: {
  compact?: boolean;
  tagline?: string;
}) {
  return (
    <Link to="/" className={`brand ${compact ? 'brand-compact' : ''}`} aria-label="KhetMitra home">
      <img src={mark} alt="" width="44" height="44" />
      <span className="brand-copy">
        <strong>KHETMITRA</strong>
        {!compact && <small>{tagline}</small>}
      </span>
    </Link>
  );
}
