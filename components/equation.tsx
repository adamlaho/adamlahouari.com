import katex from 'katex';
import 'katex/dist/katex.min.css';
import { EquationCopyButton } from './equation-copy-button';

/** KaTeX runs on the server, so the library never reaches the browser. */
export function Equation({ latex }: { latex: string }) {
  const html = katex.renderToString(latex, { displayMode: true, throwOnError: false });
  return (
    <div className="relative group my-6 py-5 border-y border-border overflow-x-auto overflow-y-hidden">
      <div dangerouslySetInnerHTML={{ __html: html }} className="text-lg" />
      <EquationCopyButton latex={latex} />
    </div>
  );
}
