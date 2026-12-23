import Link from 'next/link';
import { LINKS, PROFILE } from '@/lib/site';
import { Container, Ext } from './ui';

const PROFILES = [
  ['Google Scholar', LINKS.scholar],
  ['ORCID', LINKS.orcid],
  ['GitHub', LINKS.github],
  ['LinkedIn', LINKS.linkedin],
] as const;

export function Footer() {
  return (
    <footer className="mt-20 border-t border-border">
      <Container className="py-10 flex flex-col md:flex-row md:items-baseline justify-between gap-6 text-sm">
        <p>
          <a href={LINKS.email} className="link">{PROFILE.email}</a>
          <span className="block text-fg-muted mt-1">© {new Date().getFullYear()} {PROFILE.name}, New York</span>
        </p>
        <ul className="flex flex-wrap gap-x-6 gap-y-2">
          {PROFILES.map(([name, href]) => (
            <li key={name}><Ext href={href}>{name}</Ext></li>
          ))}
          <li><Link href="/cv" className="link">CV</Link></li>
        </ul>
      </Container>
    </footer>
  );
}
