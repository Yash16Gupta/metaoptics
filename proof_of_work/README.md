# Preliminary proof of work: Germanium-free imaging optics

This is a research-stage feasibility study, not a hardware prototype or a qualification result. The ordinary photograph restoration experiment does not use thermal data, an actual metalens point spread function, or the paper's WIRE reconstruction. The source photograph images for the demonstration are distributed with scikit-image, and attribution is included in the report.

## Reproduce the demonstration

The experiment was executed on macOS arm64 using Python 3.11.2, NumPy 1.26.4, TensorFlow 2.15.0, scikit-image 0.26.0, SciPy 1.17.1, and Matplotlib 3.11.2. The project-local virtual environment used for the MetaBox tutorial also provided these packages. No downloads are necessary if the default scikit-image data files are installed. Run from the project root:

```
python proof_of_work/01_restoration_demo.py
python proof_of_work/02_summary_figures.py
python proof_of_work/03_physics_figures.py
```

The first script creates the comparison images, model weights, metrics, and training history. Six photographs and a separate validation photograph are used before two held-out test photographs are evaluated. The corruption model is a fixed Gaussian blur plus independent additive noise. The model is a small residual CNN fit to correct a known-kernel classical deconvolution. The figures report the actual metrics from this run; the test images were not used for training or checkpoint selection. Hardware and library versions can affect exact reproducibility.

The second script creates the original conceptual illustration, material absorption plot, and visible-light RCWA convergence plot from the provided data files in `phase3`. The published images are cropped from Figures 2 and 3 (panels a–c) of Huang et al., Nature Communications 15, 1662 (2024), https://doi.org/10.1038/s41467-024-45904-w; CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). These are the paper authors' published photographs and images, not our fabricated structures or measurements.

The third script generates the thermal-radiance, illustrative PSF/MTF, computed visible-light RCWA response, published-method workflow schematic and CNN training-history figures. The 10-page report also derives the focusing phase, Fourier-modal field expansion, surrogate forward model, angular-spectrum propagation, modified Strehl objective and image-restoration problem.

The full report is compiled from `Metaoptics_Proof_of_Work.tex` located at the project root together with this directory. The associated numerical data are provided in the archive. References to the prior technical study do not imply that the infrared metalens has been simulated or fabricated.
