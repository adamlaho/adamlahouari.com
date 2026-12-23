/** Table 5 of arXiv:2610.37597, kJ/mol relative to Form II at 300 K. */
const FORMS = [
  ['III', -0.99], ['II', 0], ['VII', 2.27], ['VI', 2.66], ['VIII', 2.68], ['IX', 2.83],
] as const;

export function AcridineFigure() {
  const [W, ROW, L, R, T] = [760, 44, 96, 40, 8];
  const [lo, hi] = [-1.5, 3.5];
  const H = T + ROW * FORMS.length + 62;
  const X = (v: number) => L + ((v - lo) / (hi - lo)) * (W - L - R);
  const base = T + ROW * FORMS.length;
  const num = (v: number) => (v === 0 ? '0' : v.toFixed(2).replace('-', '−'));
  return (
    <figure>
      <svg
        viewBox={`0 0 ${W} ${H}`} className="w-full max-w-[56rem] min-w-[30rem]" role="img"
        aria-label={`Free energies relative to Form II: ${FORMS.map(([f, v]) => `Form ${f} ${num(v)}`).join(', ')} kJ/mol`}
      >
        {[-1, 0, 1, 2, 3].map((t) => (
          <g key={t}>
            <line x1={X(t)} x2={X(t)} y1={T} y2={base + 6} stroke={t ? 'var(--field-line)' : 'var(--field-muted)'} />
            <text x={X(t)} y={base + 26} textAnchor="middle" fontSize="15" fill="var(--field-muted)">{num(t).replace('.00', '')}</text>
          </g>
        ))}
        {FORMS.map(([f, v], i) => {
          const y = T + ROW * (i + 0.5);
          return (
            <g key={f}>
              <text x={0} y={y + 5} fontSize="16" fill="var(--field-fg)">Form {f}</text>
              <line x1={X(0)} x2={X(v)} y1={y} y2={y} stroke="var(--field-accent)" strokeWidth="3" />
              <circle cx={X(v)} cy={y} r="8" fill="var(--field-accent)" />
              <text
                x={X(v) + (v < 0 ? -16 : 16)} y={y + 5} fontSize="15" fill="var(--field-fg)"
                textAnchor={v < 0 ? 'end' : 'start'}
              >
                {num(v)}
              </text>
            </g>
          );
        })}
        <text x={W - R} y={H - 6} textAnchor="end" fontSize="15" fill="var(--field-muted)">
          Free energy relative to Form II (kJ/mol)
        </text>
      </svg>
      <figcaption className="mt-4 text-sm text-field-muted max-w-[46rem]">
        Gibbs free energies of six acridine polymorphs at 300 K, from Reg-TI with a fine-tuned MACE potential
        (Table 5 of arXiv:2610.37597). Form IV was not part of these calculations.
      </figcaption>
    </figure>
  );
}
