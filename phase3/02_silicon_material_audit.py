"""Audit the tabulated silicon optical constants in MetaBox.

No device simulation: compare package data with the published database sources.
Source reference files are CC0 from https://github.com/polyanskiy/refractiveindex.info-database.
"""
from pathlib import Path
import csv
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent

def read_metabox(path):
    values = {"n": [], "k": []}
    mode = None
    with path.open() as stream:
        for row in csv.reader(stream):
            if not row or not row[0].strip():
                continue
            if row[1] in values:
                mode = row[1]
            else:
                values[mode].append([float(v) for v in row])
    return np.array(values["n"]), np.array(values["k"])

def read_numeric_block(path, columns):
    pairs = []
    for line in path.read_text().splitlines():
        if line.startswith("        ") and len(line.split()) == columns:
            pairs.append([float(v) for v in line.split()])
    return np.array(pairs)

def chandler_n(wl_um):
    return np.sqrt(11.67316 + 1.0 / wl_um**2 + 0.004482633 / (wl_um**2 - 1.108205**2))

def main():
    n_tab, k_tab = read_metabox(ROOT / "vendor/metabox/src/metabox/material_data/Si_ir.csv")
    ref = HERE / "reference_data"
    shk = read_numeric_block(ref / "Shkondin.yml", 3)
    ch_k = read_numeric_block(ref / "Chandler-Horowitz.yml", 2)
    assert np.array_equal(n_tab, shk[:, [0, 1]]) and np.array_equal(k_tab, shk[:, [0, 2]])
    print(f"Exact numerical match to Shkondin: {len(n_tab)} n and {len(k_tab)} k samples")
    print(f"Coverage: {n_tab[0,0]:.2f} to {n_tab[-1,0]:.2f} micrometres")
    sel = (n_tab[:, 0] >= 8) & (n_tab[:, 0] <= 12)
    wl = n_tab[sel, 0]
    n0 = n_tab[sel, 1]
    k0 = np.interp(wl, k_tab[:, 0], k_tab[:, 1])
    n1 = chandler_n(wl)
    k1 = np.interp(wl, ch_k[:, 0], ch_k[:, 1])
    alpha0 = 4 * np.pi * 1e4 * k0 / wl
    alpha1 = 4 * np.pi * 1e4 * k1 / wl
    out = HERE / "02_silicon_material_audit_results.csv"
    np.savetxt(out, np.column_stack([wl, n0, k0, n1, k1, alpha0, alpha1]), delimiter=",", header="wavelength_um,n_metabox,k_metabox,n_chandler,k_chandler,alpha_metabox_cm_inv,alpha_chandler_cm_inv", comments="", fmt="%.12g")
    print("Mean relative n difference:", 100 * np.mean((n0-n1)/n1), "%")
    print("Absorption-coefficient ranges (cm^-1), MetaBox:", alpha0.min(), alpha0.max(), "Chandler:", alpha1.min(), alpha1.max())
    print("Output:", out)

if __name__ == "__main__":
    main()
