"""Textbook physics plots and visual summary of the existing visible-light RCWA run.
No LWIR device design or simulation is performed here.
"""
from pathlib import Path
import os
ROOT=Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.matplotlib-cache'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from scipy.constants import h,c,k
import json
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,'axes.titlesize':10,'legend.fontsize':8,'axes.spines.top':False,'axes.spines.right':False})
BLUE='#245b82'; ORANGE='#bc653a'; GREEN='#54785b'; GREY='#536675'
# Planck spectral radiance in W / (m² sr micrometre).
w=np.linspace(3,25,500)*1e-6
fig,ax=plt.subplots(figsize=(6.1,2.75),layout='constrained')
ax.axvspan(8,12,alpha=.12,color=BLUE,label='8–12 µm band')
for T,col in [(293.15,BLUE),(310,GREEN),(350,ORANGE)]:
    b=2*h*c*c/(w**5*np.expm1(h*c/(w*k*T)))*1e-6
    ax.plot(w*1e6,b,color=col,lw=1.5,label=f'{T:g} K')
ax.set(xlabel='Wavelength (µm)',ylabel='Spectral radiance (W m⁻² sr⁻¹ µm⁻¹)',xlim=(3,25));ax.legend(frameon=False,loc='upper right');ax.grid(alpha=.15)
fig.savefig(ROOT/'planck_spectrum.pdf',bbox_inches='tight');plt.close(fig)
# Illustrative Gaussian PSF and its analytical modulation transfer function.
fig,axs=plt.subplots(1,2,figsize=(7.7,2.5),layout='constrained')
x=np.linspace(-7,7,501);f=np.linspace(0,.5,301)
for sig,col in [(0.8,BLUE),(1.7,ORANGE)]:
    g=np.exp(-x*x/(2*sig**2))/(np.sqrt(2*np.pi)*sig)
    axs[0].plot(x,g,lw=1.7,label=f'σ = {sig:g} pixels',color=col)
    axs[1].plot(f,np.exp(-2*np.pi**2*sig**2*f*f),lw=1.7,color=col,label=f'σ = {sig:g} pixels')
axs[0].set(xlabel='Position (pixels)',ylabel='Normalized line-spread density',title='(a) Spatial spreading');axs[1].set(xlabel='Spatial frequency (cycles/pixel)',ylabel='MTF',ylim=(0,1.03),title='(b) Contrast transfer')
for ax in axs: ax.grid(alpha=.16);ax.legend(frameon=False)
fig.savefig(ROOT/'psf_mtf_illustration.pdf',bbox_inches='tight');plt.close(fig)
# Existing visible-light RCWA response data only, at the highest tested order.
a=np.genfromtxt(ROOT.parent/'phase3/03_metabox_convergence_results.csv',delimiter=',',names=True)
a=a[a['harmonics_each_axis']==13]
fig,axs=plt.subplots(1,2,figsize=(7.7,2.8),layout='constrained')
for lam,col,marker in [(460,BLUE,'o'),(580,GREEN,'s'),(700,ORANGE,'^')]:
    d=a[np.isclose(a['wavelength_nm'],lam,atol=.01)];d=np.sort(d,order='width_nm')
    axs[0].plot(d['width_nm'],d['tx_abs_squared'],color=col,marker=marker,lw=1.1,label=f'{lam} nm')
    axs[1].scatter(d['width_nm'],d['tx_phase_rad'],color=col,marker=marker,s=26,label=f'{lam} nm')
axs[0].set(xlabel='Tutorial scatterer width (nm)',ylabel=r'$|t_x|^2$ (field magnitude squared)',title='(a) Magnitude response');axs[1].set(xlabel='Tutorial scatterer width (nm)',ylabel='Wrapped phase (rad)',ylim=(-3.4,3.4),title='(b) Phase response');axs[1].set_yticks([-np.pi,0,np.pi],['−π','0','π'])
for ax in axs: ax.grid(alpha=.16);ax.legend(frameon=False,loc='best')
fig.savefig(ROOT/'visible_rcwa_response.pdf',bbox_inches='tight');plt.close(fig)
# Conceptual overview of the paper’s two independent computational tasks.
fig,ax=plt.subplots(figsize=(8,3.5));ax.set_xlim(0,13);ax.set_ylim(0,5);ax.axis('off')
def box(x,y,w,l,label,fc='#edf3f7'):
    ax.add_patch(FancyBboxPatch((x,y),w,l,boxstyle='round,pad=.08',facecolor=fc,edgecolor=BLUE,lw=1));ax.text(x+w/2,y+l/2,label,ha='center',va='center',fontsize=9)
def arr(x1,y1,x2,y2,col=GREY,rad=0):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=10,lw=1.05,color=col,connectionstyle=f'arc3,rad={rad}'))
ax.text(.3,4.68,'Offline optical-design workflow (published method)',ha='left',fontsize=11,weight='bold')
box(.3,3.33,2.5,.82,'Periodic-cell\nEM responses');arr(2.9,3.74,3.15,3.74);box(3.25,3.33,2.55,.82,'Fit differentiable\nresponse surrogate');arr(5.9,3.74,6.15,3.74);box(6.25,3.33,3.0,.82,'Field propagation\nand image-quality metric');arr(9.35,3.74,9.6,3.74);box(9.7,3.33,2.85,.82,'Evaluate candidate\noptical geometry')
ax.text(9.5,2.92,'Iterative gradient-based design',ha='center',fontsize=8,color=GREY)
arr(11.0,3.28,7.8,3.27,rad=-.26)
ax.plot([.3,12.5],[2.48,2.48],color='#c7ccd0',lw=.8)
ax.text(.3,2.08,'Separate image restoration (after acquisition)',ha='left',fontsize=11,weight='bold')
box(.3,.71,2.5,.83,'Acquired image',fc='#f5f5f5');arr(2.9,1.12,3.15,1.12);box(3.25,.71,2.55,.83,'Image-formation\nmodel',fc='#f5f5f5');arr(5.9,1.12,6.15,1.12);box(6.25,.71,3.0,.83,'Regularized inverse\nimage estimation',fc='#f5f5f5');arr(9.35,1.12,9.6,1.12);box(9.7,.71,2.85,.83,'Restored image',fc='#f5f5f5')
fig.savefig(ROOT/'published_workflow.pdf',bbox_inches='tight',pad_inches=.04);plt.close(fig)
# Training and validation history from the toy restoration model.
hist=json.loads((ROOT/'restoration_training.json').read_text());e=np.arange(1,len(hist['loss'])+1)
fig,ax=plt.subplots(figsize=(6.1,2.45),layout='constrained');ax.plot(e,hist['loss'],marker='o',ms=3,lw=1.4,label='Training patches',color=BLUE);ax.plot(e,hist['val_loss'],marker='s',ms=3,lw=1.4,label='Validation photograph patches',color=ORANGE);ax.set(xlabel='Epoch',ylabel='Mean squared error',xticks=[1,3,5,7,9,11,12]);ax.grid(alpha=.15);ax.legend(frameon=False);fig.savefig(ROOT/'restoration_training_curve.pdf',bbox_inches='tight');plt.close(fig)
