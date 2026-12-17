"""Plots for the concise academic proof-of-work report.
Data are from the previous material audit and visible tutorial convergence test.
The schematic is conceptual and not a fabrication layout or an optical prescription.
"""
from pathlib import Path
import os
ROOT=Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.matplotlib-cache'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch
from matplotlib import patheffects
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,'axes.titlesize':10,'legend.fontsize':8,'axes.spines.top':False,'axes.spines.right':False})
COL='#245b82';OR='#b35c2c';GREY='#6d7782'
# Evidence plots: independently verified data, and the measured truncation sensitivity.
a=np.genfromtxt(ROOT.parent/'phase3/02_silicon_material_audit_results.csv',delimiter=',',names=True)
c=np.genfromtxt(ROOT.parent/'phase3/03_metabox_convergence_summary.csv',delimiter=',',names=True)
fig,axs=plt.subplots(1,2,figsize=(7.8,2.9),layout='constrained')
ax=axs[0]
ax.plot(a['wavelength_um'],a['alpha_metabox_cm_inv'],lw=1.4,color=COL,label='MetaBox / Shkondin')
ax.plot(a['wavelength_um'],a['alpha_chandler_cm_inv'],lw=1.4,color=OR,label='Chandler-Horowitz')
ax.set(xlabel='Wavelength (µm)',ylabel='Bulk absorption (cm⁻¹)',title='(a) Silicon material data')
ax.set_xlim(8,12);ax.set_xticks([8,9,10,11,12]);ax.grid(alpha=.18);ax.legend(loc='upper right',frameon=False)
ax=axs[1];h=c['harmonics_each_axis'][:-1];errs=c['rms_complex_delta_vs_highest'][:-1]
ax.plot(h,errs,'o-',color=COL,lw=1.5,ms=4)
ax.set(xlabel='Fourier harmonics per axis',ylabel='RMS field difference',title='(b) Solver sensitivity (visible light)');ax.set_xticks([3,5,7,9,11]);ax.grid(alpha=.18);ax.set_ylim(0,.48)
ax.annotate('Compared with\n13 × 13 reference',xy=(11,errs[-1]),xytext=(7.4,.27),arrowprops={'arrowstyle':'->','color':GREY},fontsize=8,color='#384755')
fig.savefig(ROOT/'numerical_evidence.pdf',bbox_inches='tight');fig.savefig(ROOT/'numerical_evidence.png',dpi=200,bbox_inches='tight');plt.close(fig)
# Concept schematic, not a real design: generic posts and an illustrative optical system.
fig,ax=plt.subplots(figsize=(7.65,2.25));ax.set_xlim(0,12.2);ax.set_ylim(0,3.6);ax.axis('off')
# input ray cue
for y in [1.1,1.5,1.9,2.3]: ax.add_patch(FancyArrowPatch((.35,y),(2.25,y),arrowstyle='-|>',mutation_scale=10,color=OR,lw=1.1))
ax.text(1.25,2.67,'Incident light',ha='center',fontsize=10)
# generic cross-section of flat substrate with surface relief
ax.add_patch(Rectangle((2.48,.72),.27,2.05,facecolor='#a4b6c3',edgecolor='#425668',lw=.9))
for i,w in enumerate([.23,.39,.29,.42,.24,.32,.37,.23]):
 y=.81+i*.24; ax.add_patch(Rectangle((2.75,y),w,.13,facecolor=COL,edgecolor='#23465d',lw=.45))
ax.text(2.82,3.10,'Silicon meta-optic',ha='center',fontsize=9)
ax.text(2.82,.35,'Schematic section',ha='center',fontsize=8,color='#596775')
# abstract imaging output with arrow and detector panel (no design parameters)
ax.add_patch(FancyArrowPatch((3.27,1.75),(4.33,1.75),arrowstyle='-|>',mutation_scale=12,lw=1.4,color=GREY))
ax.add_patch(FancyBboxPatch((4.4,.87),1.77,1.76,boxstyle='round,pad=.08',facecolor='#e5e9ed',edgecolor='#425668',lw=1))
raw=plt.imread(ROOT/'coins_blurred.png');ax.imshow(raw,extent=(4.46,6.10,1.08,2.40),cmap='gray',vmin=0,vmax=1,aspect='auto',zorder=3)
ax.text(5.28,3.10,'Camera image',ha='center',fontsize=10)
ax.text(5.28,.35,'Synthetic example',ha='center',fontsize=8,color='#596775')
ax.add_patch(FancyArrowPatch((6.3,1.75),(7.15,1.75),arrowstyle='-|>',mutation_scale=12,lw=1.4,color=GREY))
ax.add_patch(FancyBboxPatch((7.22,1.0),2.13,1.46,boxstyle='round,pad=.08',facecolor='#f0f4f7',edgecolor=COL,lw=1))
ax.text(8.28,1.79,'Computational\nrestoration',ha='center',va='center',fontsize=10,color='#233c53')
ax.add_patch(FancyArrowPatch((9.46,1.75),(10.15,1.75),arrowstyle='-|>',mutation_scale=12,lw=1.4,color=GREY))
ax.add_patch(FancyBboxPatch((10.23,.89),1.61,1.74,boxstyle='round,pad=.08',facecolor='#fff',edgecolor='#425668',lw=1))
restored=plt.imread(ROOT/'coins_cnn.png');ax.imshow(restored,extent=(10.29,11.78,1.15,2.37),cmap='gray',vmin=0,vmax=1,aspect='auto',zorder=3)
ax.text(11.03,3.10,'Restored image',ha='center',fontsize=10)
ax.text(11.03,.35,'Toy restoration output',ha='center',fontsize=8,color='#596775')
fig.savefig(ROOT/'concept_schematic.pdf',bbox_inches='tight',pad_inches=.02);fig.savefig(ROOT/'concept_schematic.png',dpi=200,bbox_inches='tight',pad_inches=.02);plt.close(fig)
