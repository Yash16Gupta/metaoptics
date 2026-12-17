# Phase III — MetaBox smoke test

This reduced visible-light test uses the authors' MetaBox RCWA solver, not a new electromagnetic solver. It is adapted from `examples/tutorial_1_metamodeling.ipynb` at upstream commit `4cf353e0aa6d97446024700e29013ec2013e7a09` (MIT). It is not a silicon LWIR simulation, a full tutorial reproduction, or a lens result.

## Local execution

From the `metaoptics` project root, where upstream was cloned into `vendor/metabox` and a project-local environment was set up:

```sh
MPLCONFIGDIR="$PWD/.matplotlib-cache" .venv-metabox/bin/python phase3/01_metabox_smoke_test.py
```

Verified environment: macOS arm64, Python 3.11.2, TensorFlow 2.15.0, NumPy 1.26.4, SciPy 1.17.1, Matplotlib 3.11.2, CPU. The virtual environment inherits installed system packages and shadows the incompatible system NumPy with 1.26.4; system Python was not modified. MetaBox is imported directly from its pinned source, so the full install and GDS export were not tested. For another machine, use a compatible TensorFlow environment and place a checkout of the upstream commit at `vendor/metabox` relative to the project root. The example avoids deserializing upstream pickle files.

The tutorial has a variable named `TiO2` that is actually constructed from `rcwa.Material('Si3N4')`; this test uses the explicit material name, five nondegenerate widths, and three visible wavelengths. The CSV contains sampled complex field coefficients and their derived squared magnitude and wrapped phase. It makes no claim about absolute transmission efficiency, harmonic convergence, or LWIR optical performance.
