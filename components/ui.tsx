import Link from 'next/link';
import Image from 'next/image';
import type { ReactNode } from 'react';
import { PROFILE } from '@/lib/site';

export function Container({ children, className = '', prose = false }: {
  children: ReactNode; className?: string; prose?: boolean;
}) {
  return (
    <div
      className={`mx-auto w-full px-5 sm:px-8 ${className}`}
      style={{ maxWidth: prose ? 'var(--container-prose)' : 'var(--container-default)' }}
    >
      {children}
    </div>
  );
}

/** Page title block. `parent` is the one link back up. */
export function PageHeader({ title, lead, parent, children }: {
  title: ReactNode; lead?: ReactNode; parent?: { href: string; label: string }; children?: ReactNode;
}) {
  return (
    <header className="pt-12 md:pt-20 pb-10">
      <Container>
        {parent && (
          <Link href={parent.href} className="link text-sm inline-block mb-5">
            {parent.label}
          </Link>
        )}
        <h1 className="text-3xl md:text-4xl max-w-[22ch] md:max-w-[26ch]">{title}</h1>
        {lead && <p className="mt-5 text-lg text-fg-muted max-w-[42rem] leading-normal">{lead}</p>}
        {children && <div className="mt-7">{children}</div>}
      </Container>
    </header>
  );
}

/** Heading in a narrow left column, content on the right. */
export function Section({ title, children, id, wide = false }: {
  title: string; children: ReactNode; id?: string; wide?: boolean;
}) {
  return (
    <section id={id} className="py-7 md:py-9">
      <Container>
        <div className="border-t border-border pt-6 grid grid-cols-[minmax(0,1fr)] md:grid-cols-[13rem_minmax(0,1fr)] gap-x-12 gap-y-6">
          <h2 className="text-xl">{title}</h2>
          <div className={wide ? '' : 'max-w-[46rem]'}>{children}</div>
        </div>
      </Container>
    </section>
  );
}

/** Full-width violet band that holds an interactive figure. */
export function Field({ children, className = '' }: { children: ReactNode; className?: string }) {
  return (
    <div className={`field py-12 md:py-16 ${className}`}>
      <Container>{children}</Container>
    </div>
  );
}

export function Ext({ href, children, className = 'link' }: {
  href: string; children: ReactNode; className?: string;
}) {
  return (
    <a href={href} target="_blank" rel="noopener noreferrer" className={className}>
      {children}
    </a>
  );
}

export function Portrait({ className = '', sizes, priority }: {
  className?: string; sizes: string; priority?: boolean;
}) {
  if (!PROFILE.portrait) return null;
  return (
    <div className={`relative overflow-hidden rounded-[var(--radius-lg)] bg-bg-elev ${className}`}>
      <Image
        src={PROFILE.portrait} alt={PROFILE.portraitAlt} fill sizes={sizes} priority={priority}
        className="object-cover object-[50%_30%]"
      />
    </div>
  );
}
