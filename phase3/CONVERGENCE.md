# Numerical truncation study (visible-light tutorial)

This test is an extension of our reduced upstream MetaBox visible-light example, not an infrared device simulation. It compares the same 15 wavelength/geometry combinations at six odd Fourier harmonic counts per lateral axis, keeping the real-space grid fixed at 256. The code does not train a neural network or optimize a device. The 13-by-13 calculation is only the highest-order numerical reference in the run, not a validated ground truth.

## Reproduce

Use the pinned upstream MetaBox repository (commit `4cf353e0aa6d97446024700e29013ec2013e7a09`) at `vendor/metabox` relative to the project root. Use a compatible TensorFlow/NumPy environment as described in `README.md` (the smoke-test setup). Run:

```sh
.venv-metabox/bin/python phase3/03_metabox_convergence.py
```

Outputs:
- `03_metabox_convergence_results.csv`: the complex transmitted field components for every tested case, squared magnitude and wrapped phase.
- `03_metabox_convergence_summary.csv`: execution time per setting, maximum absolute complex field difference, RMS complex field difference, maximum squared-magnitude difference, and maximum circular phase difference, measured both against the highest harmonic setting and the preceding harmonic setting.

The code imports the preceding tutorial's local environment setup from `01_metabox_smoke_test.py`. This archive includes that file and the corresponding setup instructions. The code assumes the same source checkout; it does not bundle a TensorFlow environment or vendor the upstream repository. The reported runtimes are specific to the local CPU and are single-run measurements.
