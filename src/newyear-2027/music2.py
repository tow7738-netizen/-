import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
sr=48000;D=17.0;N=int(sr*D);rng=np.random.default_rng(7);dry=np.zeros((N+sr*4,2));wet=dry.copy()
def f(m):return 440*2**((m-69)/12)
def put(x,t,g=1,pan=0,w=.3):
    i=max(0,int(t*sr));x=x*g;st=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*1.3;n=min(len(st),len(dry)-i);dry[i:i+n]+=st[:n];wet[i:i+n]+=st[:n]*w
def flt(x,a,b=None,k='low'):return sosfilt(butter(2,[a,b] if b else a,k if not b else 'band',fs=sr,output='sos'),x)
def pluck(m,d=2.2,br=.55,bend=0): # gayageum-like string: Karplus-Strong
    p=int(sr/f(m));n=int(d*sr);e=rng.uniform(-1,1,p);e=flt(np.tile(e,3),1500+5500*br)[p:2*p];y=np.zeros(n+p);y[:p]=e
    for i in range(p,n+p,p-1):
        j=min(i+p-1,n+p);L=j-i;a=y[i-p:i-p+L];b=y[i-p+1:i-p+1+L];y[i:j]=.997*(.5*a+.5*b)
    y=y[:n]*np.linspace(1,0,n)**.6
    if bend:
        t=np.arange(n)/sr;ph=np.arange(n)+bend*np.exp(-t*9)*60*np.sin(t*34);y=np.interp(ph,np.arange(n),y)
    return y/np.abs(y).max()
def boom(a=150,b=52,d=.5):t=np.arange(int(d*sr))/sr;return np.sin(2*np.pi*(b*t+(a-b)*(1-np.exp(-t*28))/28))*np.exp(-t*8)
def tok(fr=900,d=.09):t=np.arange(int(d*sr))/sr;return (np.sin(2*np.pi*fr*t)+.5*np.sin(2*np.pi*fr*2.7*t))*np.exp(-t*55)
def pop(fr):t=np.arange(int(.12*sr))/sr;return np.sin(2*np.pi*(fr*t+fr*3.2*t*t))*np.exp(-t*38)*np.minimum(t*900,1)
def bell(m,d=3):t=np.arange(int(d*sr))/sr;return sum(np.sin(2*np.pi*f(m)*k*t)*a*np.exp(-t*q) for k,a,q in[(1,1,1.6),(2.0,.35,2.6),(3.01,.2,4),(5.4,.1,7)])
def shaker(d=.07):n=int(d*sr);return flt(rng.normal(0,1,n),6000,None,'high')*np.exp(-np.arange(n)/sr*60)
def pad(ms,d):
    t=np.arange(int(d*sr))/sr;y=sum(np.sin(2*np.pi*f(m)*(1+dt)*t+rng.uniform(0,6))/(1+k*.9) for m in ms for dt in(-.002,.0018) for k in range(1))
    y+=.25*sum(np.sin(4*np.pi*f(m)*t) for m in ms);return y/len(ms)*np.minimum(t/.8,1)*np.minimum((d-t)/1.2,1)
B=.6

# sparse gayageum, one breath per phrase
for i,(t,m,v) in enumerate([(.2,50,.5),(.25,62,.34),(1.2,69,.3),(2.2,74,.32),(3.2,71,.26),(3.7,69,.24),(4.4,66,.28),(5.4,64,.3),(5.4,52,.36),
 (6.2,69,.24),(6.7,71,.24),(7.2,74,.28),(7.7,76,.28),(8.3,78,.34),(8.3,57,.34),(9.1,76,.2),
 (9.9,50,.55),(9.9,62,.34),(9.95,81,.34),(10.9,78,.28),(11.4,76,.24),(11.9,74,.3),(11.9,55,.38),(12.9,71,.26),(13.4,69,.24),(13.9,74,.34),(13.9,50,.46),(14.9,81,.16)]):
    put(pluck(m,3.6,.28,1.2 if v>=.3 and m>65 else 0),t,v,((i*7)%5-2)*.12,.75)
for ms,t,d in[([50,57,62],.0,5.6),([52,59,67],5.0,3.8),([57,61,64],8.0,2.6),([50,57,62,66],9.6,3),([55,59,66],11.7,2.8),([50,57,62,69],13.6,3.4)]: put(flt(pad(ms,d),1400),t,.26,0,.5)
for c in np.arange(.25,4.7,.31): put(flt(rng.normal(0,1,2400),700)*np.exp(-np.arange(2400)/sr*70),c,.10,-.3+c*.08,.2)   # soft steps
n=int(2.4*sr);put(flt(rng.normal(0,1,n),1800,6000)*np.sin(np.linspace(0,np.pi,n))**2,5.7,.035,.2)              # paper lid
for i,(t,m) in enumerate([(7.0,86),(7.5,90),(8.1,93),(10.0,86),(14.0,93),(14.3,98)]): put(bell(m,3.5),t,.045,(i%3-1)*.4,.9)
n=int(3.6*sr);ir=rng.normal(0,1,(n,2))*np.exp(-np.arange(n)/sr*1.9)[:,None];ir=np.stack([flt(ir[:,c],5500) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
y=dry+np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in(0,1)],1)*.8
y=y[:N];y=np.tanh(y/np.abs(y).max()*1.15);y*=.9/np.abs(y).max();k=int(1.6*sr);y[-k:]*=(np.cos(np.linspace(0,np.pi,k))*.5+.5)[:,None]
wavfile.write('music2.wav',sr,(y*32767).astype(np.int16))
