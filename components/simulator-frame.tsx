"use client";

import { useEffect, useState } from 'react';
import { useTheme } from 'next-themes';

/** Embeds the Space in the theme the visitor is using. */
export function SimulatorFrame({ src }: { src: string }) {
  const { resolvedTheme } = useTheme();
  const [theme, setTheme] = useState<string>();
  // Fixed on first load: switching theme later must not restart a simulation.
  useEffect(() => {
    if (!theme && resolvedTheme) setTheme(resolvedTheme);
  }, [resolvedTheme, theme]);
  return (
    <div className="border border-border rounded-[var(--radius-lg)] overflow-hidden h-[120rem] lg:h-[106rem] bg-bg-elev">
      {theme && (
        <iframe
          src={`${src}/?__theme=${theme}`} title="MolCryst Lab simulator"
          className="w-full h-full" allow="fullscreen; clipboard-write"
        />
      )}
    </div>
  );
}
