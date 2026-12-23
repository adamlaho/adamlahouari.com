"use client";

import { Command } from 'cmdk';
import { useRouter } from 'next/navigation';
import { copyToClipboard } from '@/lib/clipboard';
import { LINKS, PROFILE } from '@/lib/site';

export interface CommandEntry {
  group: string;
  label: string;
  detail?: string;
  href: string;
}

/** Every word typed has to appear; the default matcher is far too loose for titles. */
const matches = (value: string, search: string) => {
  const text = value.toLowerCase();
  return search.toLowerCase().split(/\s+/).every((w) => text.includes(w)) ? 1 : 0;
};

/** Site search, opened from the nav or with Ctrl/Cmd + K. */
export function CommandMenu({ open, onOpenChange, entries }: {
  open: boolean; onOpenChange: (open: boolean) => void; entries: CommandEntry[];
}) {
  const router = useRouter();
  const groups = [...new Set(entries.map((e) => e.group))];
  const run = (fn: () => void) => {
    onOpenChange(false);
    fn();
  };
  const item =
    'px-3 py-2.5 rounded-[var(--radius-md)] cursor-pointer data-[selected=true]:bg-accent-soft';
  const group =
    '[&_[cmdk-group-heading]]:px-3 [&_[cmdk-group-heading]]:pt-4 [&_[cmdk-group-heading]]:pb-1 [&_[cmdk-group-heading]]:text-sm [&_[cmdk-group-heading]]:text-fg-muted';

  return (
    <Command.Dialog
      open={open}
      onOpenChange={onOpenChange}
      label="Search the site"
      filter={matches}
      overlayClassName="fixed inset-0 z-50 bg-[#1d0b33]/60"
      contentClassName="fixed z-50 left-1/2 top-[12vh] -translate-x-1/2 w-[min(40rem,calc(100vw-2rem))] bg-bg text-fg border border-border rounded-[var(--radius-lg)] overflow-hidden shadow-xl"
    >
      <Command.Input
        placeholder="Search papers, talks and pages"
        className="w-full px-5 py-4 bg-transparent border-b border-border outline-none text-base placeholder:text-fg-muted"
      />
      <Command.List className="max-h-[55vh] overflow-y-auto p-2">
        <Command.Empty className="px-3 py-6 text-fg-muted">
          Nothing matches. Try a compound, a method or a co-author.
        </Command.Empty>
        {groups.map((g) => (
          <Command.Group key={g} heading={g} className={group}>
            {entries.filter((e) => e.group === g).map((e) => (
              <Command.Item
                key={`${e.href}${e.label}`} value={`${e.label} ${e.detail ?? ''}`} className={item}
                onSelect={() => run(() => router.push(e.href))}
              >
                <span className="block leading-snug">{e.label}</span>
                {e.detail && <span className="block text-sm text-fg-muted leading-snug">{e.detail}</span>}
              </Command.Item>
            ))}
          </Command.Group>
        ))}
        <Command.Group heading="Actions" className={group}>
          <Command.Item className={item} onSelect={() => run(() => void copyToClipboard(PROFILE.email))}>
            Copy email address
          </Command.Item>
          <Command.Item className={item} onSelect={() => run(() => window.location.assign('/publications.bib'))}>
            Download all BibTeX
          </Command.Item>
          <Command.Item className={item} onSelect={() => run(() => void window.open(LINKS.scholar, '_blank', 'noopener'))}>
            Open Google Scholar profile
          </Command.Item>
        </Command.Group>
      </Command.List>
    </Command.Dialog>
  );
}
