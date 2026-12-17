"""Fourier truncation sensitivity of the visible-light MetaBox tutorial.

Reuses the material, geometry and sampling of the smoke test; no LWIR design.
"""
from pathlib import Path
import csv
import time
import numpy as np
from importlib import import_module

# Import environment setup and pinned local MetaBox from the preceding example.
smoke = import_module('01_metabox_smoke_test')
rcwa, utils, modeling = smoke.rcwa, smoke.utils, smoke.modeling
ROOT = Path(__file__).resolve().parent
HARMONICS = [3, 5, 7, 9, 11, 13]
RESOLUTION = 256

def main():
    nitride, quartz = rcwa.Material('Si3N4'), rcwa.Material('quartz')
    width = utils.Feature(vmin=70e-9, vmax=280e-9, name='width', sampling=5)
    square = rcwa.Rectangle(material=nitride, x_width=width, y_width=width)
    layer = rcwa.Layer(material=1, thickness=800e-9, shapes=[square])
    substrate = rcwa.Layer(material=quartz, thickness=1000e-9)
    cell = rcwa.UnitCell(layers=[layer, substrate], periodicity=(350e-9, 350e-9))
    incident = utils.Incidence(wavelength=np.array([460, 580, 700]) * 1e-9)
    records = []
    arr = []
    timings = []
    x_base = None
    for h in HARMONICS:
        cfg = rcwa.SimConfig(xy_harmonics=(h,h), resolution=RESOLUTION, return_tensor=True, minibatch_size=3)
        start = time.perf_counter()
        lib = modeling.sample_protocell(rcwa.ProtoUnitCell(cell), incident, cfg)
        elapsed = time.perf_counter()-start
        x, y = lib.get_training_x(), lib.get_training_y()
        assert x.shape == (15, 2) and y.shape == (15,2) and np.isfinite(y).all()
        if x_base is None: x_base = x.copy()
        else: np.testing.assert_array_equal(x, x_base)
        arr.append(y[:,0].copy()); timings.append(elapsed)
        for (lam,w),(tx,ty) in zip(x,y):
            records.append([h,h*h,lam*1e9,w*1e9,tx.real,tx.imag,ty.real,ty.imag,abs(tx)**2,np.angle(tx)])
        print(f'{h}x{h} completed in {elapsed:.2f} s', flush=True)
    arr=np.asarray(arr,dtype=np.complex128)
    ref=arr[-1]
    def errors(y,ref):
        complex_abs=np.abs(y-ref)
        mag2=np.abs(np.abs(y)**2-np.abs(ref)**2)
        phase=np.abs(np.angle(y*np.conj(ref)))
        return np.max(complex_abs), np.sqrt(np.mean(complex_abs**2)), np.max(mag2), np.max(phase)
    with (ROOT/'03_metabox_convergence_results.csv').open('w',newline='') as file:
        wr=csv.writer(file); wr.writerow(['harmonics_each_axis','fourier_modes','wavelength_nm','width_nm','tx_real','tx_imag','ty_real','ty_imag','tx_abs_squared','tx_phase_rad']); wr.writerows(records)
    summary=[]
    for i,h in enumerate(HARMONICS):
        e=errors(arr[i],ref)
        prev=errors(arr[i],arr[i-1]) if i else [float('nan')]*4
        summary.append([h,h*h,timings[i],*e,*prev])
        print(f'h={h} vs highest: max |delta t|={e[0]:.6f}, RMS={e[1]:.6f}, max |delta |t|^2|={e[2]:.6f}, max circular phase={e[3]:.6f} rad; vs previous max |delta t|={prev[0]:.6f}',flush=True)
    with (ROOT/'03_metabox_convergence_summary.csv').open('w',newline='') as file:
        wr=csv.writer(file); wr.writerow(['harmonics_each_axis','fourier_modes','runtime_s','max_complex_delta_vs_highest','rms_complex_delta_vs_highest','max_squared_magnitude_delta_vs_highest','max_phase_delta_rad_vs_highest','max_complex_delta_vs_previous','rms_complex_delta_vs_previous','max_squared_magnitude_delta_vs_previous','max_phase_delta_rad_vs_previous']);wr.writerows(summary)
    print('Saved 90 sampled responses and convergence summary.',flush=True)

if __name__=='__main__': main()
