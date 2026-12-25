import Link from 'next/link';
import type { PublicationRecord } from '@/lib/publications';

const MAX_AUTHORS = 10;

/** One paper in a list. Works on the server and inside client components. */
export function PublicationRow({ pub, citations }: { pub: PublicationRecord; citations?: number }) {
  const shown = pub.authors.slice(0, MAX_AUTHORS);
  const links = [
    [pub.type === 'thesis' ? 'theses.fr' : pub.type === 'preprint' ? null : 'Journal', pub.doiUrl],
    ['arXiv', pub.arxivUrl],
    ['PDF', pub.pdfUrl],
  ].filter((l): l is [string, string] => Boolean(l[0] && l[1]));

  return (
    <article className="py-6 border-t border-border first:border-t-0 first:pt-0">
      <h3 className="text-lg leading-snug font-semibold max-w-[44rem]">
        {pub.slug ? (
          <Link href={`/publications/${pub.slug}`} className="hover:text-accent hover:underline underline-offset-4 decoration-1">
            {pub.title}
          </Link>
        ) : (
          pub.title
        )}
      </h3>
      <p className="mt-2 text-sm text-fg-muted max-w-[46rem]">
        {shown.map((a, i) => (
          <span key={a}>
            {a.startsWith('Lahouari') ? <strong className="text-fg font-semibold">{a}</strong> : a}
            {i < shown.length - 1 && '; '}
          </span>
        ))}
        {pub.authors.length > MAX_AUTHORS && ` and ${pub.authors.length - MAX_AUTHORS} more`}
      </p>
      <p className="mt-1 text-sm">
        <em>{pub.venue}</em>
        {pub.specialIssue && <> Special issue “{pub.specialIssue}”.</>}
      </p>
      {(links.length > 0 || Boolean(citations)) && (
        <p className="mt-2 text-sm flex flex-wrap gap-x-5 gap-y-1">
          {links.map(([label, href]) => (
            <a key={label} href={href} className="link" target="_blank" rel="noopener noreferrer" aria-label={`${label}: ${pub.title}`}>
              {label}
            </a>
          ))}
          {Boolean(citations) && (
            <span className="text-fg-muted">
              Cited {citations} {citations === 1 ? 'time' : 'times'}
            </span>
          )}
        </p>
      )}
    </article>
  );
}
