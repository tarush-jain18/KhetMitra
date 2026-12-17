export function LoadingSkeleton() {
  return (
    <div className="skeleton-stack" aria-label="Loading advisories" role="status">
      {[0, 1].map((item) => (
        <div className="advisory-skeleton" key={item}>
          <div className="skeleton skeleton-heading" />
          <div className="skeleton skeleton-line" />
          <div className="skeleton skeleton-line skeleton-line-short" />
          <div className="skeleton skeleton-source" />
        </div>
      ))}
    </div>
  );
}
