"""Filmin ses kusagini sifirdan sentezler (ornek/hazir muzik yok). python ses.py cikti.wav"""
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=48000; F=24; D=[132,138,144,132,156,192]; C=np.cumsum([0]+D)/F; T=C[-1]; N=int(T*SR); t=np.arange(N)/SR; rng=np.random.default_rng(1)
mix=np.zeros((N,2)); wet=np.zeros((N,2))
def filt(x,f,k='low',o=2): return sosfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x,axis=0)
def env(p): x,y=zip(*p); return np.interp(t,x,y)
def noise(st=True): return rng.normal(size=(N,2 if st else 1))
def put(x,at,g=1.,pan=0.,w=0.):
    i=int(at*SR); x=x[:max(0,N-i)]; s=np.stack([x*np.sqrt(.5-.5*pan),x*np.sqrt(.5+.5*pan)],1)*g*1.41
    mix[i:i+len(x)]+=s; wet[i:i+len(x)]+=s*w
def tt(d): return np.arange(int(d*SR))/SR
def boom(d=5,f0=95,f1=24,drive=2.5):
    x=tt(d); ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-x*7))/SR; b=np.sin(ph)*np.exp(-x*3.2/d); n=filt(rng.normal(size=len(x)),900)*np.exp(-x*6)*3
    return np.tanh((b+n)*drive)*np.minimum(1,x*400)
def drum(): x=tt(1.1); return np.tanh(2.2*np.sin(2*np.pi*(46*x+3.2*(1-np.exp(-x*22))))*np.exp(-x*5.5))
def tone(f,d,a,r,h=(1,.35,.12,.05)):
    x=tt(d); return sum(g*np.sin(2*np.pi*f*(k+1)*x+k) for k,g in enumerate(h))*np.minimum(1,x/a)*np.minimum(1,(d-x)/r)
a,b,c,d,e,f=C[:6]; BR=e+2.15
# --- alt ton: tum film boyunca nefes alan karanlik ped (La minor / Si bemol gerilimi)
pad=sum(np.sin(2*np.pi*fr*t+np.sin(2*np.pi*r*t)*1.5+k)*g for k,(fr,r,g) in enumerate([(55,.07,1),(55.4,.05,.8),(82.4,.09,.5),(110.3,.11,.3),(116.5,.06,.18),(164.8,.08,.10)]))
E=env([(0,0),(3,.6),(b,.75),(c-.6,1.),(c-.12,0),(c+1.5,.3),(d,.7),(e-.3,1.1),(e,.4),(BR-.2,1.2),(BR,.2),(f-.5,.25),(f+1,.22),(T-1.5,.18),(T,0)])
mix+=np.stack([pad*E,np.roll(pad,900)*E],1)*.10
# 1: uzay - asteroit gecerken derin ugultu
w=filt(noise(),140); mix+=w*env([(0,.4),(.6,2.6),(3,1.1),(b,.3),(b+.1,0),(T,0)])[:,None]*.35
for i,s in enumerate([.9,2.9,4.6]): put(drum(),s,.55+.1*i,w=.5)
# 2: kent - siren, gurleme, yaklasan ates topu
x=t-b; fr=430+170*np.sin(2*np.pi*.21*x-1.2); ph=2*np.pi*np.cumsum(fr)/SR; si=np.sin(ph)+.4*np.sin(2*ph)
si=filt(si,1300)*env([(0,0),(b+.2,0),(b+1.5,1),(c-1.6,.8),(c-.9,0),(T,0)])*.028; mix+=np.stack([si*.5,si],1); wet+=np.stack([si,si],1)*1.2
rw=noise(); ro=filt(rw,420)*2.2+filt(rw,[600,2600],'band')*.35
mix+=ro*(env([(0,0),(b,0),(b+2,.10),(c-1,.55),(c-.14,1.15),(c-.10,0),(T,0)])*(1+.25*np.sin(2*np.pi*17*t)*(t>c-2.5)))[:,None]*.40
for s in np.arange(b+.6,c-.7,.95): put(drum(),s,.35+.5*(s-b)/(c-b),w=.4)
# 3: carpma - bir anlik sessizlik, sonra
put(boom(6.5,120,21,3.4),c+.02,1.05,w=.6); put(boom(4,60,28,2),c+.42,.5,-.4,.5); put(boom(4,70,26,2),c+.8,.42,.5,.5)
mix+=filt(noise(),190)*env([(0,0),(c,0),(c+.05,3.2),(c+2.5,1.8),(d-.2,1.),(d+.2,.4),(e,.6),(BR,1.),(BR+.02,0),(T,0)])[:,None]*.36
mix+=filt(noise(),[1500,6000],'band')*env([(0,0),(c,0),(c+.02,.6),(c+.8,.1),(c+4,.02),(d,0),(T,0)])[:,None]*.35
# 4: tsunami - buyuyen su duvari
wv=noise(); su=filt(wv,650)*1.6+filt(wv,[1200,7000],'band')*env([(0,0),(d,.05),(e-1.3,.35),(e-.3,1.),(e,.9),(T,.9)])[:,None]
mix+=su*(env([(0,0),(d-.05,0),(d+.3,.16),(d+3,.42),(e-.5,1.15),(e-.06,1.2),(e+.05,.0),(T,0)])*(1+.15*np.sin(2*np.pi*.9*t)))[:,None]*.42
for k,(s,fq) in enumerate([(d+.1,55),(d+1.85,58.27),(d+3.5,65.4)]):
    y=np.tanh(1.8*tone(fq,2.0,.12,.9,(1,.8,.6,.45,.3,.2,.12))); put(filt(y,800),s,.20,-.2,.7); put(filt(np.tanh(1.8*tone(fq*1.5,2.0,.2,.9,(1,.7,.5,.3,.2))),800),s,.12,.3,.7)
for i in range(16): s=e-1.6+1.5*(i/16)**.8; put(boom(.9,160,45,2.4),s,rng.uniform(.10,.26),rng.uniform(-.8,.8),.3)
# 5: catlama, gerilim, kopus
for i in range(46):
    s=e+.05+2.05*(i/46)**.65; y=rng.normal(size=int(.12*SR)); x=np.arange(len(y))/SR; y=filt(y*np.exp(-x*rng.uniform(40,140)),[rng.uniform(150,700),rng.uniform(1800,5200)],'band'); put(y,s,rng.uniform(.5,1.5),rng.uniform(-.9,.9),.5)
ris=filt(noise(),[300,3000],'band')*env([(0,0),(e,0),(BR-.12,1),(BR-.08,0),(T,0)])[:,None]**2*.38; mix+=ris
put(boom(8,140,19,4.),BR,1.15,w=.8); put(boom(5,75,24,2.4),BR+.33,.55,.5,.6); put(boom(5,65,22,2.4),BR+.75,.45,-.5,.6)
mix+=filt(noise(),260)*env([(0,0),(BR,0),(BR+.03,3.4),(BR+1.6,1.2),(f-.2,.25),(f+1.2,0),(T,0)])[:,None]*.36
mix+=filt(noise(),[900,5000],'band')*env([(0,0),(BR,0),(BR+.02,.9),(BR+1.,.12),(f,0),(T,0)])[:,None]*.32
# 6: sessizlik - seyrek camsi notalar, sonen isiklarin elektrik citirtisi, son nota
for s,fq,g in [(f+.7,440,.11),(f+2.0,523.25,.09),(f+3.1,329.63,.10),(f+4.4,246.94,.09),(f+5.5,220,.13)]:
    x=tt(3.5); y=sum(q*np.sin(2*np.pi*fq*m*x)*np.exp(-x*dv) for m,q,dv in [(1,1,1.3),(2.0,.3,2.4),(3.01,.14,4),(5.4,.05,7)])*np.minimum(1,x*250); put(y,s,g,rng.uniform(-.4,.4),1.5)
for s in np.sort(rng.uniform(f+.6,f+5,22)):
    x=tt(.05); put(np.sign(np.sin(2*np.pi*100*x))*rng.normal(size=len(x))*np.exp(-x*90),s,.035,rng.uniform(-.8,.1),.6)
put(boom(3.2,55,27,1.2),f+4.55,.42,w=.9)
# yanki
ir=rng.normal(size=(int(3.2*SR),2))*np.exp(-np.arange(int(3.2*SR))/SR*2.1)[:,None]; ir=filt(ir,3200); ir/=np.sqrt((ir**2).sum(0))
mix+=fftconvolve(wet,ir,axes=0)[:N]*.30
mix=filt(mix,22,'high'); mix=np.tanh(mix*.95); mix*=np.minimum(1,(T-t)/.8)[:,None]; mix*=.93/np.abs(mix).max()
wavfile.write(sys.argv[1],SR,(mix*32767).astype(np.int16)); print('sn',T,'tepe',np.abs(mix).max()); 
for k in range(6): q=mix[int(C[k]*SR):int(C[k+1]*SR)]; print(k+1,'RMS dB',round(20*np.log10(np.sqrt((q**2).mean())),1))
