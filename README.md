# Germanium-free thermal imaging optics: preliminary proof of work

**Yash Gupta — IIT Bombay | 17 December 2026**

The project explores whether silicon meta-optics and computational image restoration could eventually provide an alternative to imported germanium-based thermal-imaging optics. It is a preliminary, AI-assisted feasibility study, not a fabricated or validated infrared prototype.

**[Read the ten-page academic report (PDF)](Metaoptics_Proof_of_Work.pdf)**

The report covers thermal radiation, materials, wavefront control, PSF/MTF, RCWA, differentiable response surrogates, angular-spectrum propagation, broadband inverse design and computational image restoration. It separates published results, numerical groundwork and our controlled software experiment.

## What has been demonstrated

- Research precedent: Huang et al. experimentally demonstrated broadband imaging using all-silicon meta-optics. Their [paper](https://doi.org/10.1038/s41467-024-45904-w) is the starting point, not a result reproduced here.
- Numerical groundwork: ran the published MetaBox visible-light tutorial at six harmonic settings (90 total evaluations) and compared its silicon material data with independent datasets. These are not infrared lens simulations.
- Computational proof of concept: implemented a small residual CNN and compared its results with a classical deconvolution baseline on two held-out ordinary photographs degraded with synthetic blur and noise.

![Conceptual image formation and digital restoration](proof_of_work/concept_schematic.png)

### Actual restoration experiment

![Reference, synthetically degraded, classical, and learned outputs](proof_of_work/restoration_comparison.png)

| Test photograph | Synthetic input PSNR | Classical restoration PSNR | CNN correction PSNR |
| --- | ---: | ---: | ---: |
| Coffee | 26.11 dB | 27.62 dB | 28.10 dB |
| Coins | 24.37 dB | 26.43 dB | 27.39 dB |

The CNN also improved SSIM relative to the classical baseline on both held-out photographs. These images are **not thermal images**, and the synthetic blur is neither an experimental nor a simulated metalens PSF. A small controlled experiment cannot establish generalized or real-world performance.

## Reproduce

See [experiment documentation](proof_of_work/README.md). The restoration script is `proof_of_work/01_restoration_demo.py`. Training data comprise standard photographs available through scikit-image; machine-readable results and the checkpoint are in the same directory. The report's LaTeX source and figures are included. Python 3.11 and TensorFlow 2.15 were used.

For the visible-light electromagnetic verification, see [Phase III instructions](phase3/README.md). The original [MetaBox](https://github.com/luochenghuang/metabox) source was used at commit `4cf353e0aa6d97446024700e29013ec2013e7a09`; it is not vendored in this repository. For independent material and convergence tests, see [material audit](phase3/MATERIAL_AUDIT.md) and [convergence study](phase3/CONVERGENCE.md).

## Attribution and limitations

Published wafer/SEM and laboratory imaging photographs in the report are cropped from Huang et al., *Nature Communications* 15, 1662 (2024), [DOI](https://doi.org/10.1038/s41467-024-45904-w), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source photograph credits and reference-data provenance are in the report and experiment documentation. No unpublished stakeholder details, credentials, virtual environment, repository clones, or original article PDFs are included.

Next work: customer discovery, material/fabrication validation, appropriately controlled laboratory testing, and a commercial feasibility assessment. The iDEX challenge concerns domestic **germanium** lens development; it is evidence of interest in indigenous optics, not a confirmed request for germanium-free components.
