/**
 * The 65 DFT-relaxed polymorphs of the MolCryst-MLIPs paper.
 *
 * Source: Table S3 of Lahouari et al., J. Chem. Theory Comput. 2026, 22,
 * 8783-8796 (arXiv:2604.13897). PBE-D4 cells, 650 eV cutoff.
 *
 * Checked when transcribed: every cell volume recomputed from a, b, c, alpha,
 * beta, gamma agrees with the tabulated volume, and the largest relative energy
 * of each compound agrees with Table 1.
 *
 * Z and density are not in the table. Z is the number of molecules that gives a
 * sensible packing for the tabulated volume; density follows from Z, the molar
 * mass and that volume.
 */
export type Compound =
  | 'Resorcinol' | 'Pyrazinamide' | 'Niacinamide' | 'Nicotinic acid' | 'Isonicotinamide'
  | 'Durene' | 'Coumarin' | 'Benzoic acid' | 'Benzamide';

export interface Polymorph {
  compound: Compound;
  /** Cambridge Structural Database refcode. */
  refcode: string;
  /** Lattice energy relative to the most stable form of the compound, kJ/mol. */
  energy: number;
  /** a, b, c in angstrom; alpha, beta, gamma in degrees. */
  cell: [number, number, number, number, number, number];
  z: number;
  /** g/cm3 */
  density: number;
}

type Row = [Compound, string, number, Polymorph['cell'], number, number];

const ROWS: Row[] = [
  ['Resorcinol', 'RESORA03', 1.55, [10.333, 9.266, 5.562, 90.0, 90.0, 90.0], 4, 1.373],
  ['Resorcinol', 'RESORA08', 4.64, [7.785, 12.467, 5.36, 90.0, 90.0, 90.0], 4, 1.406],
  ['Resorcinol', 'RESORA13', 0.0, [10.339, 9.289, 5.555, 90.0, 90.0, 90.0], 4, 1.371],
  ['Resorcinol', 'RESORA16', 1.27, [10.327, 9.25, 5.574, 90.0, 90.0, 90.0], 4, 1.374],
  ['Pyrazinamide', 'PYRZIN01', 0.75, [14.182, 3.62, 10.476, 90.0, 100.76, 90.0], 4, 1.548],
  ['Pyrazinamide', 'PYRZIN02', 3.11, [5.655, 5.118, 9.764, 98.08, 97.62, 106.94], 2, 1.554],
  ['Pyrazinamide', 'PYRZIN14', 3.31, [22.647, 6.704, 3.595, 90.0, 100.82, 90.0], 4, 1.525],
  ['Pyrazinamide', 'PYRZIN15', 3.4, [3.596, 6.701, 22.246, 90.0, 92.32, 90.0], 4, 1.526],
  ['Pyrazinamide', 'PYRZIN16', 2.47, [5.112, 5.655, 9.78, 97.61, 98.03, 106.97], 2, 1.553],
  ['Pyrazinamide', 'PYRZIN17', 4.32, [7.124, 3.664, 10.457, 90.0, 106.0, 90.0], 2, 1.558],
  ['Pyrazinamide', 'PYRZIN18', 0.81, [14.188, 3.618, 10.473, 90.0, 100.72, 90.0], 4, 1.548],
  ['Pyrazinamide', 'PYRZIN20', 4.35, [7.124, 3.663, 10.458, 90.0, 106.02, 90.0], 2, 1.559],
  ['Pyrazinamide', 'PYRZIN21', 3.37, [3.597, 6.701, 22.248, 90.0, 91.95, 90.0], 4, 1.526],
  ['Pyrazinamide', 'PYRZIN22', 3.4, [3.596, 6.701, 22.252, 90.0, 92.47, 90.0], 4, 1.526],
  ['Pyrazinamide', 'PYRZIN23', 0.0, [14.19, 3.619, 10.468, 90.0, 100.69, 90.0], 4, 1.548],
  ['Pyrazinamide', 'PYRZIN25', 3.16, [5.111, 5.654, 9.786, 97.63, 98.01, 107.04], 2, 1.553],
  ['Pyrazinamide', 'PYRZIN27', 3.42, [3.596, 6.701, 22.251, 90.0, 92.67, 90.0], 4, 1.527],
  ['Pyrazinamide', 'PYRZIN29', 0.82, [14.193, 3.619, 10.464, 90.0, 100.67, 90.0], 4, 1.548],
  ['Niacinamide', 'NICOAM01', 0.03, [3.856, 15.472, 9.226, 90.0, 97.38, 90.0], 4, 1.486],
  ['Niacinamide', 'NICOAM05', 0.0, [3.859, 15.444, 9.228, 90.0, 97.32, 90.0], 4, 1.487],
  ['Niacinamide', 'NICOAM07', 1.47, [3.77, 14.287, 5.076, 90.0, 94.21, 90.0], 2, 1.488],
  ['Niacinamide', 'NICOAM08', 0.99, [3.724, 12.274, 12.96, 71.11, 84.77, 84.54], 4, 1.457],
  ['Niacinamide', 'NICOAM13', 0.03, [3.857, 15.481, 9.219, 90.0, 97.31, 90.0], 4, 1.486],
  ['Niacinamide', 'NICOAM17', 2.47, [10.077, 5.96, 9.736, 90.0, 100.0, 90.0], 4, 1.409],
  ['Niacinamide', 'NICOAM18', 3.02, [7.429, 7.905, 10.694, 108.02, 102.72, 96.55], 4, 1.420],
  ['Nicotinic acid', 'NICOAC01', 0.0, [7.128, 11.585, 7.001, 90.0, 114.54, 90.0], 4, 1.555],
  ['Nicotinic acid', 'NICOAC05', 1.63, [7.134, 11.597, 6.998, 90.0, 114.97, 90.0], 4, 1.558],
  ['Nicotinic acid', 'NICOAC07', 0.89, [7.141, 11.593, 7.002, 90.0, 115.13, 90.0], 4, 1.558],
  ['Nicotinic acid', 'NICOAC08', 1.7, [7.129, 11.589, 6.995, 90.0, 114.77, 90.0], 4, 1.559],
  ['Isonicotinamide', 'EHOWIH', 1.4, [10.088, 5.692, 9.899, 90.0, 98.0, 90.0], 4, 1.441],
  ['Isonicotinamide', 'EHOWIH01', 1.41, [10.098, 5.687, 9.9, 90.0, 98.02, 90.0], 4, 1.441],
  ['Isonicotinamide', 'EHOWIH03', 0.69, [10.002, 7.228, 15.689, 90.0, 90.0, 90.0], 8, 1.430],
  ['Isonicotinamide', 'EHOWIH05', 0.0, [5.053, 9.286, 12.019, 90.0, 89.67, 90.0], 4, 1.438],
  ['Isonicotinamide', 'EHOWIH07', 1.38, [10.088, 5.693, 9.9, 90.0, 97.92, 90.0], 4, 1.441],
  ['Durene', 'DURENE01', 0.0, [11.583, 5.493, 6.753, 90.0, 112.56, 90.0], 2, 1.123],
  ['Durene', 'DURENE05', 0.05, [6.759, 11.581, 5.492, 90.0, 90.0, 112.71], 2, 1.124],
  ['Durene', 'DURENE06', 0.09, [6.77, 5.493, 10.912, 90.0, 102.1, 90.0], 2, 1.124],
  ['Coumarin', 'COUMAR01', 1.42, [15.277, 5.491, 7.824, 90.0, 90.0, 90.0], 4, 1.479],
  ['Coumarin', 'COUMAR02', 1.45, [15.277, 5.491, 7.822, 90.0, 90.0, 90.0], 4, 1.479],
  ['Coumarin', 'COUMAR11', 1.57, [5.489, 7.832, 15.265, 90.0, 90.0, 90.0], 4, 1.479],
  ['Coumarin', 'COUMAR12', 1.51, [15.259, 5.492, 7.83, 90.0, 90.0, 90.0], 4, 1.479],
  ['Coumarin', 'COUMAR13', 0.0, [3.761, 15.36, 5.749, 90.0, 94.82, 90.0], 2, 1.467],
  ['Coumarin', 'COUMAR14', 1.38, [16.759, 5.86, 13.652, 90.0, 90.0, 90.0], 8, 1.448],
  ['Coumarin', 'COUMAR18', 1.93, [4.757, 6.792, 20.335, 90.0, 90.0, 90.0], 4, 1.477],
  ['Coumarin', 'COUMAR19', 1.54, [15.268, 5.493, 7.825, 90.0, 90.0, 90.0], 4, 1.479],
  ['Coumarin', 'COUMAR20', 0.12, [3.759, 15.312, 5.766, 90.0, 94.17, 90.0], 2, 1.466],
  ['Coumarin', 'COUMAR21', 1.54, [15.29, 5.495, 7.812, 90.0, 90.0, 90.0], 4, 1.479],
  ['Coumarin', 'COUMAR22', 1.54, [15.283, 5.491, 7.821, 90.0, 90.0, 90.0], 4, 1.479],
  ['Coumarin', 'COUMAR23', 1.51, [15.278, 5.491, 7.822, 90.0, 90.0, 90.0], 4, 1.479],
  ['Benzoic acid', 'BENZAC01', 0.94, [5.346, 4.989, 21.604, 90.0, 98.61, 90.0], 4, 1.424],
  ['Benzoic acid', 'BENZAC02', 1.04, [5.381, 5.003, 21.426, 90.0, 98.69, 90.0], 4, 1.423],
  ['Benzoic acid', 'BENZAC12', 0.0, [5.348, 4.985, 21.466, 90.0, 95.63, 90.0], 4, 1.424],
  ['Benzoic acid', 'BENZAC20', 0.92, [5.345, 4.989, 21.476, 90.0, 95.64, 90.0], 4, 1.423],
  ['Benzoic acid', 'BENZAC22', 1.2, [5.391, 4.996, 21.289, 90.0, 95.85, 90.0], 4, 1.422],
  ['Benzoic acid', 'BENZAC23', 1.1, [4.992, 5.367, 21.371, 95.72, 89.98, 89.99], 4, 1.424],
  ['Benzamide', 'BZAMID01', 0.3, [5.496, 4.991, 21.167, 90.0, 88.5, 90.0], 4, 1.386],
  ['Benzamide', 'BZAMID07', 1.38, [5.551, 5.072, 20.933, 90.0, 88.75, 90.0], 4, 1.366],
  ['Benzamide', 'BZAMID08', 0.11, [5.012, 5.362, 22.172, 90.0, 102.36, 90.0], 4, 1.383],
  ['Benzamide', 'BZAMID11', 0.08, [5.01, 5.363, 21.669, 90.0, 90.72, 90.0], 4, 1.382],
  ['Benzamide', 'BZAMID12', 0.02, [5.01, 5.366, 22.295, 90.0, 103.71, 90.0], 4, 1.382],
  ['Benzamide', 'BZAMID14', 0.4, [5.498, 4.992, 21.145, 90.0, 91.52, 90.0], 4, 1.387],
  ['Benzamide', 'BZAMID15', 0.34, [5.495, 4.99, 21.175, 90.0, 91.49, 90.0], 4, 1.386],
  ['Benzamide', 'BZAMID16', 0.0, [5.01, 5.364, 22.31, 90.0, 103.72, 90.0], 4, 1.382],
  ['Benzamide', 'BZAMID17', 0.16, [5.011, 5.364, 22.284, 90.0, 103.71, 90.0], 4, 1.383],
  ['Benzamide', 'BZAMID18', 0.36, [5.492, 4.989, 21.185, 90.0, 91.48, 90.0], 4, 1.387],
];

export const POLYMORPHS: Polymorph[] = ROWS.map(
  ([compound, refcode, energy, cell, z, density]) => ({ compound, refcode, energy, cell, z, density }),
);

/** Widest energy spread first, so the plot reads from open to crowded. */
export const COMPOUNDS: Compound[] = [
  'Resorcinol', 'Pyrazinamide', 'Niacinamide', 'Coumarin', 'Nicotinic acid',
  'Isonicotinamide', 'Benzamide', 'Benzoic acid', 'Durene',
];

export const MAX_ENERGY = Math.max(...POLYMORPHS.map((p) => p.energy));

/** Validation-set errors of each fine-tuned model, Table 2 of the same paper. */
export const MODEL_ERRORS: { compound: Compound; energy: number; force: number }[] = [
  { compound: 'Benzoic acid', energy: 0.128, force: 0.762 },
  { compound: 'Benzamide', energy: 0.069, force: 0.848 },
  { compound: 'Coumarin', energy: 0.161, force: 0.414 },
  { compound: 'Durene', energy: 0.159, force: 0.501 },
  { compound: 'Isonicotinamide', energy: 0.184, force: 1.043 },
  { compound: 'Nicotinic acid', energy: 0.116, force: 0.562 },
  { compound: 'Niacinamide', energy: 0.146, force: 0.695 },
  { compound: 'Pyrazinamide', energy: 0.158, force: 0.627 },
  { compound: 'Resorcinol', energy: 0.151, force: 0.377 },
];
export const MODEL_ERROR_MEAN = { energy: 0.141, force: 0.648 };

/** 3.700 meV/atom and 8.300 meV/angstrom in the repository's model table, times 0.0964853. */
export const ACRIDINE_ERRORS = { energy: 0.357, force: 0.801 };

/** Relative lattice energies against DFT, mean over systems, Table 3. */
export const BENCHMARK = [
  { model: 'MolCryst-MLIPs', mae: 0.98, tau: 0.397, stable: '9 of 9', ours: true },
  { model: 'UMA', mae: 1.21, tau: 0.145, stable: '6 of 9', ours: false },
  { model: 'MACE-MH-1 (omol)', mae: 1.99, tau: -0.044, stable: '5 of 9', ours: false },
  { model: 'Orb', mae: 3.1, tau: -0.25, stable: '4 of 7', ours: false },
];
