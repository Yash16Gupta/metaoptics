"""Educational image restoration demo with synthetic degradation of ordinary photographs.
Not a simulation or test of a thermal camera, real metalens, or the paper's WIRE method.
Training, validation and held-out test photographs are disjoint. No downloads.
"""
from pathlib import Path
import os, json
ROOT = Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR', str(ROOT.parent / '.matplotlib-cache'))
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')
import numpy as np
import tensorflow as tf
from scipy.ndimage import gaussian_filter
from skimage import data, color, img_as_float32
from skimage.metrics import peak_signal_noise_ratio, structural_similarity
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SEED=20261217
SIGMA=1.65
NOISE=0.010
PATCH=48
TRAIN=['camera','astronaut','brick','grass','gravel','text']
VALID='chelsea'
TEST=['coffee','coins']
PATCHES_PER=96
EPOCHS=12


def gray(name):
    x=img_as_float32(getattr(data,name)())
    return (color.rgb2gray(x) if x.ndim==3 else x).astype(np.float32)

def degrade(x, rng):
    return np.clip(gaussian_filter(x,SIGMA,mode='reflect')+rng.normal(0,NOISE,x.shape),0,1).astype(np.float32)

def wiener(y, reg):
    # The synthetic blur kernel is known in this toy test. Padding reduces wrap-around artifacts.
    pad=16
    z=np.pad(y,pad,mode='reflect')
    impulse=np.zeros(z.shape,dtype=np.float32); impulse[0,0]=1
    h=np.fft.rfft2(gaussian_filter(impulse,SIGMA,mode='wrap'))
    out=np.fft.irfft2(np.fft.rfft2(z)*np.conj(h)/(np.abs(h)**2+reg),s=z.shape)
    return np.clip(out[pad:-pad,pad:-pad],0,1).astype(np.float32)

def metrics(x,y):
    return {'psnr_db':float(peak_signal_noise_ratio(x,y,data_range=1)), 'ssim':float(structural_similarity(x,y,data_range=1))}

def patches(x, y, w, rng, count):
    inp=[]; target=[]
    for _ in range(count):
        i=int(rng.integers(0,x.shape[0]-PATCH+1)); j=int(rng.integers(0,x.shape[1]-PATCH+1))
        k=int(rng.integers(0,4)); flip=bool(rng.integers(0,2))
        def aug(a):
            q=np.rot90(a[i:i+PATCH,j:j+PATCH],k)
            return np.fliplr(q) if flip else q
        inp.append(np.stack((aug(y),aug(w)),axis=-1)); target.append(aug(x)[...,None])
    return np.asarray(inp,np.float32),np.asarray(target,np.float32)

def save_gray(path, x):
    Image.fromarray(np.round(np.clip(x,0,1)*255).astype(np.uint8)).save(path)

def main():
    tf.keras.utils.set_random_seed(SEED)
    rng=np.random.default_rng(SEED)
    vx=gray(VALID); vy=degrade(vx,rng)
    # Choose the baseline regularization using the validation photograph only.
    reg_grid=[0.001,0.003,0.006,0.012,0.025,0.05]
    reg=max(reg_grid,key=lambda r: metrics(vx,wiener(vy,r))['psnr_db'])
    vw=wiener(vy,reg)
    print('Selected Wiener regularization on validation:',reg,flush=True)
    train_in=[]; train_gt=[]
    for name in TRAIN:
        x=gray(name); y=degrade(x,rng); w=wiener(y,reg)
        a,b=patches(x,y,w,rng,PATCHES_PER);train_in.append(a);train_gt.append(b)
    train_in=np.concatenate(train_in);train_gt=np.concatenate(train_gt)
    val_in,val_gt=patches(vx,vy,vw,rng,128)
    # Residual CNN: learn a correction to a known-kernel classical baseline.
    src=tf.keras.Input(shape=(None,None,2)); h=src
    for dilation in [1,1,2,1]:
        h=tf.keras.layers.Conv2D(16,3,padding='same',dilation_rate=dilation,activation='relu')(h)
    d=tf.keras.layers.Conv2D(1,3,padding='same',kernel_initializer='zeros',bias_initializer='zeros')(h)
    out=tf.keras.layers.Add()([src[:,:,:,1:2],d]); model=tf.keras.Model(src,out)
    model.compile(tf.keras.optimizers.Adam(1e-3),loss='mse')
    cp=tf.keras.callbacks.ModelCheckpoint(str(ROOT/'restoration_demo.weights.h5'),save_best_only=True,save_weights_only=True,monitor='val_loss')
    hist=model.fit(train_in,train_gt,validation_data=(val_in,val_gt),batch_size=16,epochs=EPOCHS,verbose=2,callbacks=[cp])
    model.load_weights(ROOT/'restoration_demo.weights.h5')
    report={'seed':SEED,'synthetic_gaussian_sigma_px':SIGMA,'noise_std_0_to_1':NOISE,'train_images':TRAIN,'validation_image':VALID,'test_images':TEST,'train_patches':len(train_gt),'validation_patches':len(val_gt),'model_parameters':model.count_params(),'epochs':EPOCHS,'best_epoch':int(np.argmin(hist.history['val_loss'])+1),'wiener_regularization_validation_selected':reg,'scores':{}}
    plt.rcParams.update({'font.size':10,'axes.titlesize':10,'font.family':'DejaVu Sans'})
    fig,axes=plt.subplots(2,4,figsize=(10.4,5.1),layout='constrained')
    for r,name in enumerate(TEST):
        x=gray(name); y=degrade(x,rng);w=wiener(y,reg)
        a=np.stack((y,w),axis=-1)[None,...]
        z=np.clip(model(a,training=False).numpy()[0,:,:,0],0,1)
        report['scores'][name]={k:metrics(x,v) for k,v in [('blurred',y),('wiener',w),('cnn',z)]}
        print(name,report['scores'][name],flush=True)
        for c,(lab,v,k) in enumerate([('Reference photo',x,None),('Synthetic blur + noise',y,'blurred'),('Classical restoration',w,'wiener'),('Learned correction',z,'cnn')]):
            ax=axes[r,c];ax.imshow(v,cmap='gray',vmin=0,vmax=1);ax.axis('off')
            if k:
                m=report['scores'][name][k]; ax.set_title(f'{lab}\n{m["psnr_db"]:.2f} dB | SSIM {m["ssim"]:.3f}')
            else: ax.set_title(lab+'\n'+name.capitalize()+' (held out)')
            save_gray(ROOT/f'{name}_{k or "reference"}.png',v)
    fig.savefig(ROOT/'restoration_comparison.png',dpi=220,bbox_inches='tight');plt.close(fig)
    (ROOT/'restoration_metrics.json').write_text(json.dumps(report,indent=2))
    (ROOT/'restoration_training.json').write_text(json.dumps({k:[float(v) for v in vs] for k,vs in hist.history.items()},indent=2))
    print('Wrote results to',ROOT,flush=True)

if __name__=='__main__': main()
