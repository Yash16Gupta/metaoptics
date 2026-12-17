"""Small visible-light RCWA test using the upstream MetaBox Tutorial 1 geometry.

Purpose: verify that the authors' actual electromagnetic solver runs. This
is not an LWIR lens, a trained surrogate, or a reproduction of the paper.
Upstream: https://github.com/Luochenghuang/metabox (MIT), commit 4cf353e.
Requires a working TensorFlow 2.15 / NumPy 1.26 environment and the repo source.
"""
from pathlib import Path
import csv
import os
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".matplotlib-cache"))
sys.path.insert(0, str(ROOT / "vendor" / "metabox" / "src"))

import numpy as np
import tensorflow as tf
from metabox import rcwa, utils, modeling


def main():
    # Tutorial 1 uses Si3N4 despite its TiO2 variable name in the notebook.
    # Use the actual material name, and avoid the degenerate endpoints.
    nitride = rcwa.Material("Si3N4")
    quartz = rcwa.Material("quartz")
    period = 350e-9
    wavelengths = np.array([460, 580, 700]) * 1e-9
    incidence = utils.Incidence(wavelength=wavelengths)
    width = utils.Feature(vmin=70e-9, vmax=280e-9, name="width", sampling=5)
    square = rcwa.Rectangle(material=nitride, x_width=width, y_width=width)
    layer = rcwa.Layer(material=1, thickness=800e-9, shapes=[square])
    substrate = rcwa.Layer(material=quartz, thickness=1000e-9)
    cell = rcwa.UnitCell(layers=[layer, substrate], periodicity=(period, period))
    config = rcwa.SimConfig(xy_harmonics=(7, 7), resolution=256,
                            return_tensor=True, minibatch_size=5)
    start = time.perf_counter()
    lib = modeling.sample_protocell(rcwa.ProtoUnitCell(cell), incidence, config)
    elapsed = time.perf_counter() - start
    print("TensorFlow", tf.__version__, "NumPy", np.__version__)
    x = lib.get_training_x()
    y = lib.get_training_y()
    print("Input shape:", x.shape, "Complex output shape:", y.shape)
    assert x.shape == (15, 2) and y.shape == (15, 2), (x.shape, y.shape)
    assert np.isfinite(x).all() and np.isfinite(y).all()
    out = Path(__file__).with_name("01_metabox_smoke_test_results.csv")
    with out.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["wavelength_nm", "width_nm", "t_x_real", "t_x_imag", "t_y_real", "t_y_imag", "abs_t_x_squared", "phase_x_rad"])
        for (lam, p), (tx, ty) in zip(x, y):
            writer.writerow([float(lam * 1e9), float(p * 1e9), float(tx.real), float(tx.imag), float(ty.real), float(ty.imag), float(abs(tx)**2), float(np.angle(tx))])
    print(f"Completed {len(x)} visible-light simulations in {elapsed:.2f} s")
    print("Squared x-component field magnitude min/max:", np.min(np.abs(y[:, 0])**2), np.max(np.abs(y[:, 0])**2))
    print("Output:", out)


if __name__ == "__main__":
    main()
