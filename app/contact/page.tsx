import type { Metadata } from 'next';
import { Container, Ext, PageHeader } from '@/components/ui';
import { ContactForm } from './contact-form';
import { LINKS, PROFILE } from '@/lib/site';

export const metadata: Metadata = {
  title: 'Contact',
  description: 'Write to Adam Lahouari about research, positions, talks or student projects.',
  alternates: { canonical: '/contact' },
};

export default function Page() {
  return (
    <>
      <PageHeader
        title="Contact"
        lead="For collaborations, positions, talks or student projects. I usually answer within two or three business days."
      />
      <Container className="grid lg:grid-cols-[minmax(0,36rem)_minmax(0,1fr)] gap-x-20 gap-y-12">
        <ContactForm />
        <div>
          <h2 className="text-xl">Write directly</h2>
          <p className="mt-3 text-lg"><a href={LINKS.email} className="link break-words">{PROFILE.email}</a></p>
          <p className="mt-5 text-fg-muted">
            Department of Chemical and Biomolecular Engineering
            <br />NYU Tandon School of Engineering
            <br />{PROFILE.location}
          </p>
          <ul className="mt-6 space-y-2">
            <li><Ext href={LINKS.linkedin}>LinkedIn</Ext></li>
            <li><Ext href={LINKS.scholar}>Google Scholar</Ext></li>
            <li><Ext href={LINKS.github}>GitHub</Ext></li>
            <li><Ext href={LINKS.orcid}>ORCID {PROFILE.orcid}</Ext></li>
          </ul>
        </div>
      </Container>
    </>
  );
}
