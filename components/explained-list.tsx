import Link from 'next/link';
import { EXPLAINED, explainedHref } from '@/lib/explained';
import { longDate } from '@/lib/papers';

export function ExplainedList({ limit }: { limit?: number }) {
  return (
    <ul>
      {EXPLAINED.slice(0, limit).map((e) => (
        <li key={e.slug} className="py-6 border-t border-border first:border-t-0 first:pt-0">
          <Link href={explainedHref(e.slug)} className="group grid grid-cols-[5.5rem_minmax(0,1fr)] sm:grid-cols-[8rem_minmax(0,1fr)] gap-x-6 items-start">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={`/explained/${e.slug}.jpg`} alt="" width={270} height={480} loading="lazy" className="w-full rounded-[var(--radius-lg)] aspect-[4/5] object-cover object-[50%_18%]" />
            <span>
              <span className="block text-xl font-semibold leading-snug text-accent group-hover:underline underline-offset-4 decoration-1">{e.title}</span>
              <span className="block mt-2">{e.summary}</span>
              <span className="block mt-2 text-sm text-fg-muted">
                {longDate(e.date).replace(/^\w+, /, '')}{e.video && `, with a ${e.video.seconds}-second video`}
              </span>
            </span>
          </Link>
        </li>
      ))}
    </ul>
  );
}
