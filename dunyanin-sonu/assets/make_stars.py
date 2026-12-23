"""Iki motorun da kullandigi yildiz haritasini uretir (equirect)."""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(7); W,H=8192,4096
img=np.zeros((H,W,3),np.float32)
n=26000
z=rng.uniform(-1,1,n); lon=rng.uniform(0,1,n)
y=((0.5-np.arcsin(z)/np.pi)*(H-1)).astype(int); x=(lon*(W-1)).astype(int)
m=rng.pareto(1.5,n)*0.09; m=np.clip(m,0.03,3)
t=rng.uniform(0,1,(n,1)); col=(1-t)*np.array([1,.82,.65])+t*np.array([.7,.83,1])
for c in range(3): np.add.at(img[...,c],(y,x),m*col[:,c])
img=gaussian_filter(img,(0.75,0.75,0))*4.5
# soluk samanyolu
yy,xx=np.mgrid[0:H//8,0:W//8]; la=(0.5-yy/(H/8))*np.pi; lo=xx/(W/8)*2*np.pi
d=np.sin(la)*.5+np.cos(la)*np.cos(lo-1)*.86
nz=sum(gaussian_filter(rng.normal(size=d.shape),s,mode='wrap')*s for s in(3,8,20,40)); nz=(nz-nz.min())/np.ptp(nz)
mw=np.exp(-(d/.16)**2)*nz**2*.16
mw=np.asarray(Image.fromarray(mw.astype(np.float32)).resize((W,H),Image.BICUBIC))
img+=mw[...,None]*np.array([.75,.8,1])
Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'stars.jpg'),quality=92)
