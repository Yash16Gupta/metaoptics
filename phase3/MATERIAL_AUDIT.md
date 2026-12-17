# Silicon optical constants audit

This is a material-data comparison, not a device simulation. The numerical tables included in MetaBox are checked against an independent copy of their original database record, and compared with a separate dataset.

## Reproduction

With a Python environment containing NumPy and the upstream MetaBox repository (commit `4cf353e0aa6d97446024700e29013ec2013e7a09`) placed at `vendor/metabox` relative to the project root, run:

```
python phase3/02_silicon_material_audit.py
```

The script generates `phase3/02_silicon_material_audit_results.csv`, containing 401 wavelength samples from 8 to 12 micrometres. The script verifies the exact numerical match of the MetaBox n and k tables to the Shkondin record, then evaluates the independent Chandler-Horowitz data. Absorption coefficients describe bulk material only.

Data source: [RefractiveIndex.INFO database (CC0)](https://github.com/polyanskiy/refractiveindex.info-database/tree/master/database/data/main/Si/nk). Original references are preserved in the two YAML records. The comparison does not establish wafer-specific optical constants or performance of any optical device.
