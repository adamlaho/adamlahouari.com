import type { PublicationRecord } from './publications';

export interface CitationFormats {
  acs: string;
  apa: string;
  chicago: string;
  bibtex: string;
  ris: string;
}

interface Name { last: string; first: string }

/** The BibTeX entry carries the full author names, so every style is built from it. */
export function fullAuthors(pub: PublicationRecord): Name[] {
  const field = pub.bibtex.match(/author\s*=\s*\{([^}]*)\}/)?.[1] ?? '';
  return field.split(' and ').filter(Boolean).map((n) => {
    const [last, first = ''] = n.split(',').map((x) => x.trim());
    return { last, first };
  });
}

/** "Jean-Philip" gives "J.-P.", "Mark E." gives "M. E." */
const initials = (first: string) =>
  first.split(' ').map((w) => w.split('-').map((p) => `${p[0]}.`).join('-')).join(' ');

const doiOf = (pub: PublicationRecord) => pub.doiUrl?.replace('https://doi.org/', '');

export function citationsFor(pub: PublicationRecord): CitationFormats {
  const names = fullAuthors(pub);
  const j = pub.journal;
  const doi = doiOf(pub);
  const url = pub.doiUrl ?? '';
  const arxiv = pub.arxivUrl?.split('/').pop();
  const thesis = pub.type === 'thesis';

  const short = names.map((n) => `${n.last}, ${initials(n.first)}`);
  const acsNames = short.length > 10 ? `${short.slice(0, 10).join('; ')}; et al.` : short.join('; ');
  const apaNames =
    short.length > 20
      ? `${short.slice(0, 19).join(', ')}, … ${short[short.length - 1]}`
      : short.length > 1
        ? `${short.slice(0, -1).join(', ')}, & ${short[short.length - 1]}`
        : short[0];
  const natural = names.map((n, i) => (i ? `${n.first} ${n.last}` : `${n.last}, ${n.first}`));
  const chicagoNames =
    natural.length > 10
      ? `${natural.slice(0, 7).join(', ')}, et al`
      : natural.length > 1
        ? `${natural.slice(0, -1).join(', ')}, and ${natural[natural.length - 1]}`
        : natural[0];
  const stop = (s: string) => (s.endsWith('.') ? s : `${s}.`);

  const acsVenue = j
    ? `${j.abbrev} ${pub.year}${j.volume ? `, ${j.volume} (${j.issue}), ${j.first}–${j.last}` : ''}. DOI: ${doi}`
    : thesis
      ? `Ph.D. Thesis, Sorbonne Université, Paris, ${pub.year}. ${url}`
      : `arXiv 2026, arXiv:${arxiv}. DOI: ${doi}`;
  const longVenue = j
    ? `${j.name}${j.volume ? `, ${j.volume}(${j.issue}), ${j.first}–${j.last}` : ''}. ${url}`
    : thesis
      ? `[Doctoral dissertation, Sorbonne Université]. ${url}`
      : `arXiv. ${url}`;
  const chicagoVenue = j
    ? `${j.name}${j.volume ? ` ${j.volume} (${j.issue}): ${j.first}–${j.last}` : ''}. ${url}.`
    : thesis
      ? `PhD diss., Sorbonne Université. ${url}.`
      : `arXiv:${arxiv}. ${url}.`;

  const ris = [
    `TY  - ${thesis ? 'THES' : j ? 'JOUR' : 'UNPB'}`,
    `TI  - ${pub.title}`,
    ...names.map((n) => `AU  - ${n.last}, ${n.first}`),
    `PY  - ${pub.year}`,
    ...(j
      ? [`T2  - ${j.name}`, ...(j.volume ? [`VL  - ${j.volume}`, `IS  - ${j.issue}`, `SP  - ${j.first}`, `EP  - ${j.last}`] : [])]
      : [`PB  - ${thesis ? 'Sorbonne Université' : 'arXiv'}`]),
    ...(doi && !thesis ? [`DO  - ${doi}`] : []),
    `UR  - ${url}`,
    'ER  -',
  ].join('\n');

  return {
    acs: `${stop(acsNames)} ${pub.title}. ${acsVenue}`,
    apa: `${apaNames} (${pub.year}). ${pub.title}. ${longVenue}`,
    chicago: `${stop(chicagoNames)} ${pub.year}. “${pub.title}.” ${chicagoVenue}`,
    bibtex: pub.bibtex,
    ris,
  };
}
