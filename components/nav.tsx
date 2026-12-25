"use client";

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useTheme } from 'next-themes';
import { Menu, Moon, Search, Sun, X } from 'lucide-react';
import { CommandMenu, type CommandEntry } from './command-menu';

const LINKS = [
  { name: 'Research', href: '/research' },
  { name: 'Publications', href: '/publications' },
  { name: 'New papers', href: '/new-papers' },
  { name: 'Software', href: '/software' },
  { name: 'Talks', href: '/talks' },
  { name: 'CV', href: '/cv' },
  { name: 'About', href: '/about' },
  { name: 'Contact', href: '/contact' },
];

export function Nav({ entries }: { entries: CommandEntry[] }) {
  const [menu, setMenu] = useState(false);
  const [search, setSearch] = useState(false);
  const { resolvedTheme, setTheme } = useTheme();
  const pathname = usePathname();

  useEffect(() => setMenu(false), [pathname]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setSearch((open) => !open);
      } else if (e.key === 'Escape') setMenu(false);
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, []);

  const current = (href: string) => pathname === href || pathname.startsWith(`${href}/`);
  const icon = 'grid place-items-center w-11 h-11 rounded-[var(--radius-md)] hover:bg-bg-elev';

  return (
    <nav aria-label="Main" className="sticky top-0 z-40 bg-bg border-b border-border">
      <div className="mx-auto max-w-[var(--container-default)] px-5 sm:px-8 h-16 flex items-center justify-between">
        <Link href="/" className="wide font-semibold text-lg tracking-[-0.015em] whitespace-nowrap">
          Adam Lahouari
        </Link>
        <div className="flex items-center gap-1">
          <ul className="hidden lg:flex items-center gap-6 mr-4 text-sm">
            {LINKS.map((l) => (
              <li key={l.href}>
                <Link
                  href={l.href}
                  aria-current={current(l.href) ? 'page' : undefined}
                  className={`block py-2 border-b-2 ${
                    current(l.href)
                      ? 'border-accent text-fg font-semibold'
                      : 'border-transparent text-fg-muted hover:text-fg'
                  }`}
                >
                  {l.name}
                </Link>
              </li>
            ))}
          </ul>
          <button type="button" className={icon} onClick={() => setSearch(true)} aria-label="Search the site" title="Search (Ctrl or Cmd + K)">
            <Search className="w-5 h-5" />
          </button>
          <button
            type="button" className={icon}
            onClick={() => setTheme(resolvedTheme === 'dark' ? 'light' : 'dark')}
            aria-label="Switch between light and dark"
          >
            {/* Both icons are rendered; CSS shows the right one, so nothing flickers on load. */}
            <Moon className="w-5 h-5 dark:hidden" />
            <Sun className="w-5 h-5 hidden dark:block" />
          </button>
          <button
            type="button" className={`${icon} lg:hidden -mr-2`} onClick={() => setMenu((m) => !m)}
            aria-expanded={menu} aria-controls="mobile-menu" aria-label={menu ? 'Close menu' : 'Open menu'}
          >
            {menu ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>
      {menu && (
        <ul id="mobile-menu" className="lg:hidden border-t border-border px-5 sm:px-8 py-2">
          {LINKS.map((l) => (
            <li key={l.href}>
              <Link
                href={l.href} aria-current={current(l.href) ? 'page' : undefined}
                className={`block py-3 ${current(l.href) ? 'font-semibold text-accent' : ''}`}
              >
                {l.name}
              </Link>
            </li>
          ))}
        </ul>
      )}
      <CommandMenu open={search} onOpenChange={setSearch} entries={entries} />
    </nav>
  );
}
