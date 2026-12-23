import { BENCHMARK } from '@/lib/polymorphs';

/** Error in relative lattice energy for four models, Table 3 of the paper. */
export function BenchmarkFigure() {
  const max = 3.5;
  return (
    <figure>
      <table className="w-full text-sm">
        <thead className="text-field-muted text-left align-bottom">
          <tr>
            <th scope="col" className="font-normal pb-3 pr-4">Model</th>
            <th scope="col" className="font-normal pb-3 w-1/2">Mean error in relative lattice energy (kJ/mol)</th>
            <th scope="col" className="font-normal pb-3 pl-4 hidden sm:table-cell">Rank correlation, Kendall τ</th>
            <th scope="col" className="font-normal pb-3 pl-4">Stable form found within 2 kJ/mol</th>
          </tr>
        </thead>
        <tbody>
          {BENCHMARK.map((m) => (
            <tr key={m.model} className="border-t border-field-line">
              <th scope="row" className={`py-3 pr-4 text-left ${m.ours ? 'font-semibold' : 'font-normal'}`}>{m.model}</th>
              <td className="py-3">
                <span className="flex items-center gap-3">
                  <span
                    className="block h-5 rounded-r-sm"
                    style={{ width: `${(m.mae / max) * 85}%`, background: m.ours ? 'var(--field-accent)' : '#8a76a3' }}
                  />
                  <span className="tabular-nums">{m.mae.toFixed(2)}</span>
                </span>
              </td>
              <td className="py-3 pl-4 tabular-nums hidden sm:table-cell">{m.tau.toFixed(3).replace('-', '−')}</td>
              <td className="py-3 pl-4 tabular-nums">{m.stable}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <figcaption className="mt-5 text-sm text-field-muted max-w-[46rem]">
        Fine-tuned models and three foundation models against PBE-D4, averaged over the nine compounds of
        MolCryst-MLIPs (Table 3 of the paper). Orb averages leave out durene and benzamide.
      </figcaption>
    </figure>
  );
}
