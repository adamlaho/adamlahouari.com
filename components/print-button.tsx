"use client";

/** Print styles in styles/globals.css turn the page into a paper CV. */
export function PrintButton() {
  return (
    <button type="button" className="btn btn-primary" onClick={() => window.print()}>
      Print or save as PDF
    </button>
  );
}
